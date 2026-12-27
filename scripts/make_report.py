"""Turn the saved runs into the report and the evaluation sheet."""
import csv
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(ROOT, "results")
DOCS = os.path.join(ROOT, "docs")

ORDER = ["base", "hybrid", "open-prompt", "chunk-1200"]

METRICS = [
    ("accuracy_pct", "Accuracy, all 25"),
    ("accuracy_answerable_pct", "Accuracy, 20 answerable"),
    ("accuracy_easy_pct", "Accuracy, easy (10)"),
    ("accuracy_hard_pct", "Accuracy, hard (10)"),
    ("refusal_rate_unanswerable_pct", "Correct refusals, 5 unanswerable"),
    ("hallucination_rate_pct", "Hallucination rate (answered an unanswerable)"),
    ("wrong_answer_pct", "Wrong answer given, 20 answerable"),
    ("answers_citing_page_pct", "Answers that cite a page"),
    ("fabricated_citation_pct", "Fabricated page citations"),
    ("avg_response_s", "Average response time (s)"),
    ("p95_response_s", "p95 response time (s)"),
]


def load_runs() -> list:
    runs = []
    for path in glob.glob(os.path.join(RESULTS, "*.json")):
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
        if data.get("summary"):
            runs.append(data)
    runs.sort(key=lambda r: ORDER.index(r["meta"]["tag"]) if r["meta"]["tag"] in ORDER else 99)
    return runs


def esc(text: str) -> str:
    return (text or "").replace("|", "\\|").replace("\n", " ").strip()


def write_sheet(run: dict) -> None:
    path = os.path.join(RESULTS, f"evaluation_sheet_{run['meta']['tag']}.csv")
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["ID", "Difficulty", "Question", "Answerable", "Expected answer",
                         "Model answer", "Refused", "Pages cited", "Gold pages",
                         "Correct", "Fact coverage", "Hallucinated", "Seconds"])
        for record in run["records"]:
            writer.writerow([
                record["id"], record["difficulty"], record["question"],
                "yes" if record["answerable"] else "no", record["expected_answer"],
                record["answer"], "yes" if record["refused"] else "no",
                " ".join(map(str, record["cited_pages"])),
                " ".join(map(str, record["source_pages"])),
                "yes" if record["correct"] else "no", record["fact_coverage"],
                "yes" if record["hallucinated"] else "no", record["total_s"],
            ])
    print(f"wrote {path}")


def metrics_table(runs: list) -> str:
    header = "| Metric | " + " | ".join(run["meta"]["tag"] for run in runs) + " |"
    divider = "|---|" + "---|" * len(runs)
    lines = [header, divider]
    for key, label in METRICS:
        cells = [str(run["summary"].get(key, "-")) for run in runs]
        lines.append(f"| {label} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def ablation_table(base: dict, other: dict) -> str:
    lines = ["| Metric | before (base) | after | change |", "|---|---|---|---|"]
    for key, label in METRICS:
        before = base["summary"].get(key, 0)
        after = other["summary"].get(key, 0)
        try:
            delta = round(float(after) - float(before), 2)
            delta_text = f"{delta:+.2f}"
        except (TypeError, ValueError):
            delta_text = "-"
        lines.append(f"| {label} | {before} | {after} | {delta_text} |")
    return "\n".join(lines)


def question_table(run: dict) -> str:
    lines = ["| ID | Level | Question | Answer given | Correct | Pages | s |",
             "|---|---|---|---|---|---|---|"]
    for record in run["records"]:
        answer = esc(record["answer"])[:220]
        if len(record["answer"]) > 220:
            answer += "..."
        pages = ", ".join(map(str, record["cited_pages"])) or "-"
        mark = "yes" if record["correct"] else "**no**"
        lines.append(f"| {record['id']} | {record['difficulty']} | {esc(record['question'])} "
                     f"| {answer} | {mark} | {pages} | {record['total_s']:.1f} |")
    return "\n".join(lines)


def failure_notes() -> str:
    path = os.path.join(ROOT, "eval", "failure_notes.md")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as handle:
            return handle.read().strip()
    return "_Not written yet._"


def main() -> None:
    runs = load_runs()
    if not runs:
        raise SystemExit("no finished runs in results/ yet")

    base = runs[0]
    best = max(runs, key=lambda run: run["summary"]["accuracy_pct"])
    meta = base["meta"]
    env = meta["environment"]
    memory = base.get("memory", {})

    parts = [
        "# Evaluation",
        "",
        f"Document: {meta['document']['title']}, {meta['document']['pages']} pages "
        f"([source]({meta['document']['url']})), sha256:{meta['document_fingerprint']}",
        "",
        f"Run on {env['platform']}, {env['cpu_count']} CPU core(s), {env['ram_gb']} GB RAM, "
        f"Python {env['python']}.",
        "",
        f"Configuration: `{meta['config']}`",
        "",
        "## Headline numbers",
        "",
        metrics_table(runs),
        "",
    ]

    if memory:
        parts += [
            f"Peak memory during the run: **{memory['peak_total_mb']:.0f} MB** total "
            f"({memory['peak_app_mb']:.0f} MB assistant process + "
            f"{memory['peak_model_server_mb']:.0f} MB model server).",
            "",
        ]

    parts += [
        "**Made something up, counting wrong answers too:** "
        + ", ".join(f"{r['meta']['tag']} {sum(1 for q in r['records'] if not q['correct'] and not q['refused'])} "
                    f"of {len(r['records'])}" for r in runs) + ".",
        "",
        "How each number is produced:",
        "",
        "* **Accuracy** counts a question correct when the answer contains the facts I listed "
        "for it in `eval/questions.json` (at least 75% of them) and does not refuse.",
        "* **Hallucination rate** is the share of the five unanswerable questions that got an "
        "answer instead of a refusal. That is the definition that matters to a user: the "
        "document does not say, and the assistant said something anyway.",
        "* **Wrong answer given** is the share of the 20 answerable questions that got a "
        "confident but incorrect answer. The rest of the misses were refusals.",
        "* **A refusal** is `NOT_FOUND` or a first sentence that says the document does not give "
        "the answer.",
        "* **Fabricated citation** means the answer cited a page the retriever never returned.",
        "* **Response time** is retrieval plus generation, measured around the call.",
        "",
        "## All 25 questions: " + best["meta"]["tag"] + " run",
        "",
        "Every answer below is verbatim model output. Full text, including the passages each "
        "answer was built from, is in `results/" + best["meta"]["tag"] + ".json` and "
        f"`results/evaluation_sheet_{best['meta']['tag']}.csv`.",
        "",
        question_table(best),
        "",
        "## The changed choice",
        "",
    ]

    if len(runs) > 1:
        for other in runs[1:]:
            parts += [
                f"### base vs {other['meta']['tag']}",
                "",
                f"`{other['meta']['config']}`",
                "",
                ablation_table(base, other),
                "",
            ]
    else:
        parts += ["_Only one run so far._", ""]

    parts += ["## The three worst failures, and what I would fix next", "", failure_notes(), ""]

    path = os.path.join(DOCS, "EVALUATION.md")
    os.makedirs(DOCS, exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(parts))
    print(f"wrote {path}")
    for run in runs:
        write_sheet(run)


if __name__ == "__main__":
    main()
