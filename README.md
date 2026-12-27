# Local document question answering

Ask questions about a 233-page university syllabus and get an answer with the
page it came from. The language model runs on your own machine. No API key, no
cloud call, nothing leaves the laptop.

```
$ python app.py --ask "What does Unit II of 22ADE76N Generative AI cover?"

Unit II of 22ADE76N Generative AI covers Generative Adversarial network (GAN)
including its introduction, various architectures such as Deep Convolution GAN,
Wasserstein GAN with Gradient Penalty (WGAN-GP), Conditional GAN (CGAN), and advanced
models like Progressive GAN, StyleGAN, and StyleGAN2. [p. 181]

Pages used: p. 181
```

The document is the B.E. (Artificial Intelligence and Data Science) scheme and
syllabus book from Chaitanya Bharathi Institute of Technology, Hyderabad: 233
pages, built on the AICTE model curriculum. It is in `data/source.pdf` and is
public at the URL in `data/SOURCE.md`.

## Run it (under 10 minutes on a fast connection)

You need Python 3.9+ and [Ollama](https://ollama.com/download). Almost all of the time
is the 2.2 GB model download, so a slow connection takes longer. On a Mac, type
`python3` wherever this page says `python`.

```bash
# 1. the local model server and two small models (~2.2 GB together)
ollama serve                    # in its own terminal; skip if the Ollama app is running
ollama pull qwen2.5:3b          # 3.09B parameters, under the 4B limit
ollama pull nomic-embed-text    # embeddings, 274 MB

# 2. this repository
git clone https://github.com/Slok9931/reducate-ai-ds-intern-assignment
cd reducate-ai-ds-intern-assignment
python -m pip install -r requirements.txt

# 3. build the search index once (25 seconds on an M2 MacBook)
python scripts/build_index.py

# 4. ask questions
python web.py                   # in the browser, with the PDF beside the answers
python app.py                   # or in the terminal
```

First question takes a few seconds longer while Ollama loads the model. Use Chrome, Edge
or Brave for the browser version, because the page tags rely on their PDF viewer.

If `data/source.pdf` is missing, `python scripts/fetch_document.py` downloads it
again from the public URL and checks it is 233 pages.

## How it works

Four files do the real work, and none of them is longer than a page:

| Step | File | What it does |
|---|---|---|
| Read the PDF | `rag/document.py` | One page at a time, so every chunk knows its page. Repeated header and footer lines are dropped first, otherwise half of every chunk is boilerplate. |
| Chunk | `rag/document.py` | 900-character windows with 180 characters of overlap. A chunk never crosses a page break, because a citation you cannot check is worse than no citation. |
| Retrieve | `rag/retrieval.py` | Hybrid search, top 5: `nomic-embed-text` similarity combined with BM25 keyword matching. The experiment in `docs/EVALUATION.md` compares it with similarity search alone. |
| Answer | `rag/answer.py` | The five passages go to the model with one instruction that matters: answer only from these passages, cite the page in brackets, and reply `NOT_FOUND` if they do not contain the answer. |

The model's page numbers are not reliable, so the app removes them and picks the
source page itself, from the retrieved passage that best supports the answer
(`source_pages` in `rag/answer.py`). On the saved hybrid run, the model's page matched
the expected page for 6 of 10 correct answers and the app's choice for 9 of 10; the
tenth is page 99, which also lists that course. I built this after seeing those
failures, so it needs testing on new questions. The evaluation tables score the
model's own citations. The app also prints the retrieved passages.

`rag/index.py` caches the vectors in `index/`. It saves progress after every
batch, so a slow machine can stop and resume without starting over.

## Measuring it

```bash
python scripts/run_eval.py --tag base        # 25 questions, similarity search only
python scripts/run_eval.py --tag hybrid --config hybrid   # one thing changed: the search
python scripts/make_report.py                # rebuild docs/EVALUATION.md
```

The 25 questions (10 easy, 10 hard, 5 the document cannot answer) are in
`eval/questions.json`, each with the answer I expect and the page it is on.
`python scripts/verify_questions.py` checks that the expected facts really appear on
the page they claim. It skips three questions whose answers need adding up or counting.

### What the two runs found

Measured on a MacBook with an M2 chip and 8 GB of memory, running Qwen2.5 3B. If you
run the commands above on another machine, they start fresh and replace the results in
`results/` and `docs/EVALUATION.md` with yours. The table below is typed by hand.

| Metric | base (similarity only) | hybrid (similarity + BM25) |
|---|---|---|
| Accuracy, all 25 | 40% | **60%** |
| Accuracy, 20 answerable | 25% | **50%** |
| Accuracy, easy 10 | 30% | **70%** |
| Accuracy, hard 10 | 20% | **30%** |
| Wrong answer given, 20 answerable | 40% | **20%** |
| Made up an answer, 5 unanswerable | 0% | 0% |
| Made up or wrong, all 25 | 32% | **16%** |
| Cited a page it was never given | 8% | 12% |
| Average response time | 4.8 s | 3.8 s |
| Peak memory | 2573 MB | 2550 MB |

**The one change was the search method.** A syllabus is full of exact codes such as
`22ADE76N`. Similarity search blurs them together and keyword search does not. The
right page was found for 17 of the 20 answerable questions, up from 14, and accuracy
rose 20 points.

**What it did not fix:** totals inside tables, and page citations. Both are in the
failure analysis. The speed gap is partly an artefact, because the base run includes
loading the model. Without the first two questions the averages are 4.2 s and 3.8 s.

Results, the before/after table and the failure analysis are in
**[docs/EVALUATION.md](docs/EVALUATION.md)**. The same numbers as a spreadsheet:
`results/evaluation_sheet_*.csv`.

## Repository layout

```
web.py, static/         ask questions in the browser (standard library only, works offline)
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
  the point: narrow is why it refuses instead of guessing when the document is silent.
* Retrieval is by text similarity, so a question whose wording shares no words
  with the syllabus can still miss. The failure list in the evaluation says
  where that bites.

## AI tools

I used AI assistance to write this code and to draft this README. The index build and
both evaluation runs were done on my own laptop. `docs/TOOLS_AND_TIME.md` says which tools, where,
and how long each part took. I can walk through any file in it live.
