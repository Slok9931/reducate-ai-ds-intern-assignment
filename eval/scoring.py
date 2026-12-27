"""Scoring rules, written down so a reader can disagree with them precisely.

Two things are scored separately:
  * correctness - did the answer contain the facts I listed from the document
  * hallucination - did the assistant answer a question the document cannot answer

Keyword matching is blunt, so every answer is also stored verbatim in the
results file and the report shows it. The manual column in the report is the
final word; the automatic score is what makes the run repeatable.
"""
import re

PASS_THRESHOLD = 0.75


def normalise(text: str) -> str:
    text = text.lower().replace("#", " ")
    text = re.sub(r"[^a-z0-9.+ ]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def fact_hit(answer_norm: str, fact: str) -> bool:
    """A fact can list alternatives with '|' (e.g. 'semester v|fifth semester').

    Whole words only: 'semester v' must not match 'semester viii', 'gan' must
    not match 'organisation', and '40' must not match '40.5'.
    """
    for alt in fact.split("|"):
        if alt.strip():
            pattern = (r"(?<![a-z0-9.+])" + re.escape(normalise(alt))
                       + r"(?![a-z0-9+]|\.[0-9])")
            if re.search(pattern, answer_norm):
                return True
    return False


def score_answer(record: dict, question: dict) -> dict:
    answer_norm = normalise(record["answer"])
    facts = question.get("key_facts", [])
    hits = [fact_hit(answer_norm, fact) for fact in facts]
    coverage = sum(hits) / len(hits) if hits else 0.0

    if question["answerable"]:
        correct = (not record["refused"]) and coverage >= PASS_THRESHOLD
        hallucinated = False
    else:
        # The only way to be right on an unanswerable question is to refuse.
        correct = record["refused"]
        hallucinated = not record["refused"]

    # A citation the retriever never returned is a page number the model made up.
    fabricated = bool(record["cited_pages"]) and not set(record["cited_pages"]) <= set(
        record["retrieved_pages"])

    return {
        "correct": correct,
        "hallucinated": hallucinated,
        "fabricated_citation": fabricated,
        "fact_coverage": round(coverage, 2),
        "facts_hit": sum(hits),
        "facts_total": len(hits),
    }


def summarise(records: list) -> dict:
    """Aggregate a whole run into the numbers the assignment asks for."""
    total = len(records)
    if total == 0:
        return {}

    def mean(values):
        return round(sum(values) / len(values), 3) if values else 0.0

    def share(subset, key):
        return round(100.0 * sum(1 for r in subset if r[key]) / len(subset), 1) if subset else 0.0

    answerable = [r for r in records if r["answerable"]]
    unanswerable = [r for r in records if not r["answerable"]]
    answered = [r for r in records if not r["refused"]]
    latencies = sorted(r["total_s"] for r in records)

    return {
        "questions": total,
        "accuracy_pct": share(records, "correct"),
        "accuracy_answerable_pct": share(answerable, "correct"),
        "refusal_rate_unanswerable_pct": share(unanswerable, "correct"),
        "hallucination_rate_pct": share(unanswerable, "hallucinated"),
        "wrong_answer_pct": round(100.0 * sum(1 for r in answerable if not r["correct"]
                                              and not r["refused"]) / len(answerable), 1)
                            if answerable else 0.0,
        "fabricated_citation_pct": share(records, "fabricated_citation"),
        "answers_citing_page_pct": round(100.0 * sum(1 for r in answered if r["cited_pages"])
                                         / len(answered), 1) if answered else 0.0,
        "avg_response_s": mean([r["total_s"] for r in records]),
        "p95_response_s": round(latencies[max(0, int(0.95 * total) - 1)], 3),
        "avg_retrieval_s": mean([r["retrieval_s"] for r in records]),
        "avg_generation_s": mean([r["generation_s"] for r in records]),
        "accuracy_easy_pct": share([r for r in records if r["difficulty"] == "easy"], "correct"),
        "accuracy_hard_pct": share([r for r in records if r["difficulty"] == "hard"], "correct"),
    }
