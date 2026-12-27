# Local document question answering

Ask questions about a 233-page university syllabus and get an answer with the
page it came from. The language model runs on your own machine. No API key, no
cloud call, nothing leaves the laptop.

```
$ python app.py --ask "How long is the Semester End Examination for 22CSC15N Operating Systems?"

The Semester End Examination for 22CSC15N Operating Systems is 3 hours long. [p. 104]

Pages used: p. 104
Passages retrieved:
  p. 104  score 0.72  22CSC15N OPERATING SYSTEMS Instruction 3 L Hours per Week
                       Duration of SEE 3 Hours SEE 60 Marks CIE 40 Marks Credits 3 ...
```

The document is the B.E. (Artificial Intelligence and Data Science) scheme and
syllabus book from Chaitanya Bharathi Institute of Technology, Hyderabad: 233
pages, built on the AICTE model curriculum. It is in `data/source.pdf` and is
public at the URL in `data/SOURCE.md`.

## Run it (about 8 minutes, most of it downloading)

You need Python 3.9+ and [Ollama](https://ollama.com/download).

```bash
# 1. the local model server and two small models (~2.2 GB together)
ollama pull qwen2.5:3b          # 3.09B parameters, under the 4B limit
ollama pull nomic-embed-text    # embeddings, 274 MB
ollama serve                    # if it is not already running

# 2. this repository
git clone <this repo> && cd <this repo>
python -m pip install -r requirements.txt

# 3. build the search index once (about a minute on a laptop)
python scripts/build_index.py

# 4. ask questions
python app.py
```

First question takes a few seconds longer while Ollama loads the model.

If `data/source.pdf` is missing, `python scripts/fetch_document.py` downloads it
again from the public URL and checks it is 233 pages.

## How it works

Four files do the real work, and none of them is longer than a page:

| Step | File | What it does |
|---|---|---|
| Read the PDF | `rag/document.py` | One page at a time, so every chunk knows its page. Repeated header and footer lines are dropped first, otherwise half of every chunk is boilerplate. |
| Chunk | `rag/document.py` | 900-character windows with 180 characters of overlap. A chunk never crosses a page break, because a citation you cannot check is worse than no citation. |
| Retrieve | `rag/retrieval.py` | Dense cosine similarity over `nomic-embed-text` vectors, top 5. BM25 and a hybrid of the two are also here; they are what the experiment in `docs/EVALUATION.md` compares. |
| Answer | `rag/answer.py` | The five passages go to the model with one instruction that matters: answer only from these passages, cite the page in brackets, and reply `NOT_FOUND` if they do not contain the answer. |

The app always prints the retrieved passages next to the answer, so the page is
visible even when the model forgets to cite it.

`rag/index.py` caches the vectors in `index/`. It saves progress after every
batch, so a slow machine can stop and resume without starting over.

## Measuring it

```bash
python scripts/run_eval.py --tag base        # 25 questions, the shipped setup
python scripts/run_eval.py --tag hybrid --config hybrid   # one thing changed
python scripts/make_report.py                # rebuild docs/EVALUATION.md
```

The 25 questions (10 easy, 10 hard, 5 the document cannot answer) are in
`eval/questions.json`, each with the answer I expect and the page it is on.
`python scripts/verify_questions.py` checks that every expected answer really
appears on the page it claims, so the test set cannot drift away from the
document.

### What the two runs found

These are the committed results, from a single-core Linux sandbox with 1.9 GB of
memory running Qwen2.5-1.5B-Instruct, because that is what the machine could
hold. **They are not laptop numbers, and the shipped default is the 3B model.**
Run the two commands above on your own machine and every number below is replaced
by yours.

| Metric | base (dense retrieval) | hybrid (dense + BM25) |
|---|---|---|
| Accuracy, all 25 | 40.0% | **56.0%** |
| Accuracy, 20 answerable | 40.0% | **50.0%** |
| Accuracy, hard 10 | 20.0% | 20.0% |
| Correct refusals, 5 unanswerable | 40.0% | **80.0%** |
| Hallucination rate | 60.0% | **20.0%** |
| Fabricated page citations | 0.0% | 0.0% |
| Average response time | 26.7 s | 28.2 s |
| Peak memory | 1697 MB | 1706 MB |

The one change was retrieval: dense cosine only, then dense plus BM25 fused by
reciprocal rank. BM25 wins on exact tokens like `22ADC53N` and `22ADE84N`, which
is where a syllabus lives, so the unanswerable questions stopped being answered
and accuracy rose 16 points for 1.5 seconds of extra latency. The hard questions
did not improve at all, and `docs/EVALUATION.md` says why.

Results, the before/after table and the failure analysis are in
**[docs/EVALUATION.md](docs/EVALUATION.md)**. The same numbers as a spreadsheet:
`results/evaluation_sheet_*.csv`.

## Repository layout

```
app.py                  ask questions from the terminal
rag/                    the assistant: document, retrieval, answer, index, memory
scripts/                fetch the PDF, build the index, run the evaluation, build the report
eval/questions.json     the 25 test questions and their expected answers
eval/scoring.py         how an answer is scored
results/                one JSON per run, plus CSV sheets
docs/EVALUATION.md      measured results and failure analysis
docs/UNIVERSITY_SCORING.md   25 private universities scored for AI-campus fit
docs/TOOLS_AND_TIME.md  tools used, time spent, first week plan
```

## Using another document

Any public PDF works:

```bash
python scripts/fetch_document.py --url https://example.org/report.pdf --out data/source.pdf
rm -rf index && python scripts/build_index.py
```

Change the model, chunk size, retriever or prompt in `rag/config.py`; each
preset there is one named experiment.

## What this does not do

* It answers one document at a time. There is no cross-document search.
* It has no memory between questions.
* It is not a chat assistant. The prompt is deliberately narrow, and that is
  the point: narrow is what makes the citations trustworthy.
* Retrieval is by text similarity, so a question whose wording shares no words
  with the syllabus can still miss. The failure list in the evaluation says
  where that bites.

## AI tools

I used AI assistance to write this code and to draft this README, and I ran
every command in it myself. `docs/TOOLS_AND_TIME.md` says which tools, where,
and how long each part took. I can walk through any file in it live.
