"""Run the 25 test questions and save every answer with its score.

Progress is written after each question, so a slow laptop can stop and resume:

    python scripts/run_eval.py --tag base
    python scripts/run_eval.py --tag base          # picks up where it left off
    python scripts/run_eval.py --tag base --reset  # start over
"""
import argparse
import json
import os
import platform
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import psutil

from rag import answer, config as config_module, document, index, retrieval
from rag.memory import MemorySampler
from eval import scoring


def load_state(path: str) -> dict:
    if os.path.exists(path):
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    return {"records": []}


def save_state(path: str, state: dict) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(state, handle, indent=2)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tag", required=True, help="name for this run, e.g. base")
    parser.add_argument("--config", default="base", choices=list(config_module.PRESETS))
    parser.add_argument("--pdf", default="data/source.pdf")
    parser.add_argument("--questions", default="eval/questions.json")
    parser.add_argument("--results-dir", default="results")
    parser.add_argument("--limit", type=int, default=0, help="only run the first N questions")
    parser.add_argument("--reset", action="store_true", help="discard saved progress")
    args = parser.parse_args()

    cfg = config_module.get(args.config)
    with open(args.questions, encoding="utf-8") as handle:
        questions = json.load(handle)["questions"]
    if args.limit:
        questions = questions[:args.limit]

    state_path = os.path.join(args.results_dir, f"{args.tag}.json")
    meta = {
        "tag": args.tag,
        "config": cfg.describe(),
        "config_fields": {k: v for k, v in cfg.__dict__.items()},
        "document": json.load(open(args.questions, encoding="utf-8"))["document"],
        "document_fingerprint": document.fingerprint(args.pdf),
        "environment": {
            "platform": platform.platform(),
            "python": platform.python_version(),
            "cpu_count": os.cpu_count(),
            "ram_gb": round(psutil.virtual_memory().total / 1e9, 1),
        },
    }

    # Only resume a run that used the same settings on the same machine.
    # Otherwise old answers would be reported under the new model's name.
    state = {"records": []} if args.reset else load_state(state_path)
    if state["records"] and any(state.get("meta", {}).get(key) != meta[key]
                                for key in ("config_fields", "document_fingerprint", "environment")):
        print(f"{args.tag}: saved answers came from another setup, starting over")
        state = {"records": []}
    state["meta"] = meta
    done = {record["id"] for record in state["records"]}
    todo = [q for q in questions if q["id"] not in done]

    if not todo:
        print(f"{args.tag}: all {len(state['records'])} questions already answered")
        state["summary"] = scoring.summarise(state["records"])
        save_state(state_path, state)
        print(json.dumps(state["summary"], indent=2))
        return

    embed_documents, embed_query = answer.make_embedders(cfg)
    chunks, vectors = index.ensure_index(cfg, args.pdf, embed_documents)
    retriever = retrieval.make(cfg, chunks, vectors)
    print(f"{args.tag}: {len(todo)} question(s) to run, {len(chunks)} passages indexed")

    with MemorySampler() as memory:
        for question in todo:
            result = answer.answer_question(question["question"], retriever, cfg, embed_query)
            record = {
                "id": question["id"],
                "difficulty": question["difficulty"],
                "answerable": question["answerable"],
                "question": question["question"],
                "expected_answer": question["expected_answer"],
                "source_pages": question["source_pages"],
                "answer": result["answer"],
                "refused": result["refused"],
                "cited_pages": result["cited_pages"],
                "retrieved_pages": result["retrieved_pages"],
                "passages": result["passages"],
                "retrieval_s": result["retrieval_s"],
                "generation_s": result["generation_s"],
                "total_s": result["total_s"],
                "tokens": result["tokens"],
            }
            record.update(scoring.score_answer(record, question))
            state["records"].append(record)
            save_state(state_path, state)
            print(f"  {record['id']} correct={record['correct']!s:5} "
                  f"{record['total_s']:5.1f}s  {record['answer'][:70]!r}")

    state["memory"] = memory.report()
    state["summary"] = scoring.summarise(state["records"])
    save_state(state_path, state)
    print(json.dumps(state["summary"], indent=2))
    print(f"saved -> {state_path}")


if __name__ == "__main__":
    main()
