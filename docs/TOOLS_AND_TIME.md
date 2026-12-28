# Tools used, time spent, and week one

One page, as asked.

## What I used, and where

**AI assistants did much of the drafting.** Instinct wrote the first draft of the code
and of these documents. Claude Code then ran the evaluation on my laptop, fixed the
scoring rules, checked the university data and updated the write-ups. Specifically:

| Part | How it was made |
|---|---|
| `rag/` and `app.py` | Drafted by the assistant, then read line by line by me. I changed the chunking to keep page boundaries and added the resumable index after the first build ran out of time. |
| The 25 test questions | Written with the assistant's help against the document, and checked by `scripts/verify_questions.py`, which fails if a fact is not on the page it claims. Three answers that need adding up or counting were checked by hand instead. I ran it and fixed two questions it rejected. |
| `docs/EVALUATION.md` | Generated from the run files by `scripts/make_report.py`. Every number in it comes from a run that actually executed. |
| The scoring rules | Tightened with Claude Code before the final runs, because the first version passed some wrong answers. |
| The university sheet | Reputation follows a fixed rule on NIRF 2025 rank. The other six scores are judgement from general public information, drafted with the assistant. Sources for ranks and grades are listed in the sheet's write-up. |
| Source page selection in the app, setup steps | Written by Claude after reviewing the repository against the brief. |
| The browser page (`web.py`, `static/index.html`) | Written by Claude Code at my request. |
| The pitch video | Claude Code drafted the script and I recorded every clip myself. It also recorded the app screen, blurred my background, and did the cuts, captions and graphics. |
| README, this page, the failure analysis | Drafted with the assistants. |

Tools that touched the work: a local Qwen2.5 3B model through Ollama
(no cloud model, no paid API), `nomic-embed-text` for embeddings, `pypdf` for text
extraction, and an AI assistant for writing. No part of the running system calls
an external service.

I can explain any file in the repository on a live call, including the parts I
kept from the draft, and I can say why each one is there.

## Time spent

About 4 hours in total, not counting the videos. That covers the code, the test
questions, the evaluation runs, the university sheet and the write-up.

What took the longest was not writing code. It was deciding what counts as a
correct answer. The first scoring rules gave credit for some wrong answers and
counted an honest "not specified" as an invention, so they had to be fixed.

## What I would build in week one

**Days one and two: make the answers safe to show.** Fix the page citations, then
answer credit totals from parsed tables instead of asking the model to read them. Add
rewordings of every test question and rerun. Target: no wrong page on a correct answer,
and wrong answers on the answerable set down from 20% to under 10%.

**Day three: test bigger models on the same questions.** If a 7B model is much better,
the pitch becomes "a small model on every laptop, a larger one on your campus server",
with the data staying inside the university either way.

**Days four and five: build a campus pack for Coding Pro.** Load one partner
university's syllabus, exam rules and placement report, and run the same tests on
them. A Dean who sees their own course codes answered with the page number understands
the product in ten seconds. The same test harness could also check Planto's on-device
assistant against a customer's own documents before a demo.

If there is time left, turn the top of the university sheet into account plans, starting
with the four universities whose place held up when I changed the weights.
