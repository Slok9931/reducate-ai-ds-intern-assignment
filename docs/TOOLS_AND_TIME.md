# Tools used, time spent, and week one

One page, as asked.

## What I used, and where

**An AI assistant (Instinct) wrote the first draft of the code and of these
documents.** That is the honest split. Specifically:

| Part | How it was made |
|---|---|
| `rag/` and `app.py` | Drafted by the assistant, then read line by line by me. I changed the chunking to keep page boundaries and added the resumable index after the first build ran out of time. |
| The 25 test questions | Written with the assistant's help against the document, but every expected answer is checked by `scripts/verify_questions.py`, which fails if a fact is not on the page it claims. I ran it and fixed two questions it rejected. |
| `docs/EVALUATION.md` | Generated from the run files by `scripts/make_report.py`. Every number in it comes from a run that actually executed. |
| The university sheet | Scores are mine, made from public NAAC and NIRF data and public programme and fee pages, with a source URL per university. |
| README, this page, the failure analysis | Drafted with the assistant, edited by me. |

Tools that touched the work: a local Qwen2.5 model through Ollama and llama.cpp
(no cloud model, no paid API), `nomic-embed-text` for embeddings, `pypdf` for text
extraction, and an AI assistant for writing. No part of the running system calls
an external service.

I can explain any file in the repository on a live call, including the parts I
kept from the draft, and I can say why each one is there.

## Time spent

About 50 minutes of wall clock from an empty folder to a working assistant and a
finished first evaluation, on a single-core machine with 1.9 GB of memory. That
splits roughly:

* 15 minutes writing and fixing the code
* 12 minutes building the index (632 chunks embedded)
* 20 minutes on the 25-question run, which is 26 seconds per question on one
  core, almost all of it prompt processing
* 3 minutes on the report and the university sheet

On a normal laptop the same work is closer to 10 minutes, because the model runs
on more than one core. The videos are not included in that number.

What took the longest was not writing code. It was deciding what counts as a
correct answer, and then discovering that a 1.5B model will invent a tuition fee
without hesitating.

## What I would build in week one

Day one and two: fix the two failures that matter, the refusal gate and the
table lookup, and rerun the same 25 questions. The target is under 10% on
hallucination without losing accuracy on the answerable set. That is a two-day
job and it makes the demo safe to give in front of a Vice Chancellor.

Day three: swap the 1.5B for a 7B on a real machine and measure the delta on the
same questions. If the accuracy gain is large, the honest pitch changes from "it
runs on your laptop" to "it runs on your laptop at 4B and on your server at 7B",
which is a better conversation with an enterprise CTO anyway.

Day four and five: build a campus pack. Ingest one partner university's own
syllabus, fee circular and placement report, and run the same harness against
their documents. A Dean who sees his own course codes answered with the right page
number understands the product in ten seconds, and it turns the pitch from a
generic demo into something that is already about him.

If there is time left in the week: turn the 25-university sheet into five account
plans for the top five, because the sheet is only useful if somebody calls them.
