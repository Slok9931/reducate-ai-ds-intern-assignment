"""Score the universities and regenerate the table in the report.

    python scripts/score_universities.py

Every score is 1 to 5. The weights are here, not hidden in a spreadsheet, so
anyone can change one and see the ranking move.
"""
import csv
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "data", "universities.csv")
RANKED = os.path.join(ROOT, "data", "universities_ranked.csv")
REPORT = os.path.join(ROOT, "docs", "UNIVERSITY_SCORING.md")
START, END = "<!-- TABLE:START -->", "<!-- TABLE:END -->"

# Why these weights: the first question a buyer asks is "what do I get that I
# cannot build", so the size of the gap carries the most weight. Money and
# decision speed decide whether a deal can close at all. Placement intensity
# decides whether they will pay for outcomes rather than software.
WEIGHTS = {
    "ai_gap": 0.20,
    "scale": 0.15,
    "money": 0.15,
    "speed": 0.15,
    "placement": 0.15,
    "reputation": 0.10,
    "region": 0.10,
}


def weighted(row: dict) -> float:
    return round(20 * sum(float(row[key]) * weight for key, weight in WEIGHTS.items()), 1)


def main() -> None:
    with open(SOURCE, encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        row["score"] = weighted(row)
    rows.sort(key=lambda r: -r["score"])

    with open(RANKED, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    lines = ["| # | University | City, State | NAAC | NIRF 2025 | Gap | Scale | Money | Speed | Placement | Reputation | Region | Score |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for position, row in enumerate(rows, start=1):
        lines.append(
            f"| {position} | {row['university']} | {row['city']}, {row['state']} | {row['naac']} "
            f"| {row['nirf_2025']} | {row['ai_gap']} | {row['scale']} | {row['money']} | {row['speed']} "
            f"| {row['placement']} | {row['reputation']} | {row['region']} | **{row['score']}** |")
    table = "\n".join(lines)

    if not os.path.exists(REPORT):
        print(table)
        print(f"\n(no {REPORT} to update; table printed instead)")
        return

    with open(REPORT, encoding="utf-8") as handle:
        text = handle.read()
    if START not in text or END not in text:
        raise SystemExit(f"{REPORT} needs the {START} and {END} markers")
    head, rest = text.split(START, 1)
    _, tail = rest.split(END, 1)
    with open(REPORT, "w", encoding="utf-8") as handle:
        handle.write(head + START + "\n" + table + "\n" + END + tail)
    print(f"wrote {RANKED} and updated the table in {REPORT} ({len(rows)} universities)")


if __name__ == "__main__":
    sys.exit(main())
