"""Check that every gold answer really appears on the page it claims.

This is the guard against writing test questions from memory: each key fact
must be found in the text of one of the pages listed for that question.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rag import document
from eval.scoring import normalise


def main() -> None:
    pdf = sys.argv[1] if len(sys.argv) > 1 else "data/source.pdf"
    questions_path = "eval/questions.json"
    pages = document.strip_running_lines(document.load_pages(pdf))
    questions = json.load(open(questions_path, encoding="utf-8"))["questions"]

    problems = 0
    for question in questions:
        if not question["answerable"] or question.get("derived"):
            continue
        for fact in question["key_facts"]:
            alternatives = [normalise(a) for a in fact.split("|") if a.strip()]
            found_on = [
                page for page in question["source_pages"]
                if any(alt in normalise(pages[page - 1]) for alt in alternatives)
            ]
            status = "ok" if found_on else "MISSING"
            if not found_on:
                problems += 1
            print(f"{question['id']:4} {status:8} fact={fact!r:45} pages={question['source_pages']}")
    print(f"\n{problems} fact(s) not found on their stated page")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
