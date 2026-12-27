"""Retrieve passages, ask the local model, and keep the page trail.

The answer is only half the output: every answer carries the passages it was
built from, so the page is always visible even when the model forgets to cite.
"""
import re
import time

from . import llm
from .retrieval import tokenize

STRICT_SYSTEM = """You answer questions about one document using only the passages supplied.

Rules:
1. Answer in at most three sentences.
2. After every claim, put the page number of the passage it came from in square
   brackets, like this: [p. 104].
3. Use only the passages. Do not use outside knowledge.
4. If the passages do not answer the question, reply with exactly NOT_FOUND and
   nothing else."""

OPEN_SYSTEM = """You are a helpful assistant answering questions about a document.

Answer in at most three sentences and mention the page you used in square
brackets, like this: [p. 104]. If the document does not cover it, answer from
your general knowledge."""

# Accepts [p. 104], [p. 5, p. 24], (page 104) and [pages 5, 24].
CITATION = re.compile(r"[\[(]\s*(?:pp?|pages?)\b\.?\s*\d[^\])]*[\])]", re.IGNORECASE)
NOT_FOUND = "NOT_FOUND"
# Small models often decline in their own words instead of the exact token.
DECLINES = re.compile(
    r"\b(?:not|n't)\s+(?:\w+\s+){0,2}(?:specified|provided|mentioned|stated|given|available|found"
    r"|specify|provide|mention|state|contain|include)\b", re.IGNORECASE)


def make_embedders(config):
    """Two embed functions: documents get the 'document' prefix, queries 'query'."""
    def embed_documents(texts):
        return llm.embed(config.embed_base_url, config.embed_model,
                         [config.embed_doc_prefix + t for t in texts])

    def embed_query(texts):
        return llm.embed(config.embed_base_url, config.embed_model,
                         [config.embed_query_prefix + t for t in texts])

    return embed_documents, embed_query


def build_prompt(question: str, passages: list) -> list:
    blocks = []
    for number, (_, chunk) in enumerate(passages, start=1):
        blocks.append(f"[{number}] (page {chunk['page']})\n{chunk['text']}")
    user = "Passages:\n\n" + "\n\n".join(blocks) + f"\n\nQuestion: {question}"
    return [{"role": "user", "content": user}]


def is_refusal(answer: str) -> bool:
    """True when the assistant declined, by token or in plain words.

    Only the first sentence counts, so an answer that adds a caveat at the
    end is still an answer.
    """
    text = answer.strip()
    if NOT_FOUND in text.upper()[:40]:
        return True
    return bool(DECLINES.search(re.split(r"(?<=[a-z0-9)\]][.!?])\s", text, maxsplit=1)[0]))


def display_text(answer: str) -> str:
    """The answer as shown to a reader.

    The model's page numbers are not reliable, so they are removed here, and
    source_pages() works the page out from the retrieved passages.
    """
    text = CITATION.sub("", answer)
    text = re.sub(r"^\s*\[\d\]\s*", "", text)   # a copied passage number
    text = re.sub(r"[ \t]+([.,;:])", r"\1", text)
    text = re.sub(r"([.!?])\.+", r"\1", text)
    return text.strip()


def source_pages(answer: str, question: str, passages: list, limit: int = 1) -> list:
    """Pick the retrieved page whose text best supports the answer.

    The model's own page number is often wrong, so the app works it out from
    the passages instead. Words the answer adds beyond the question count
    double, and words found in fewer passages count for more.
    """
    def words(text):
        return set(tokenize(text))

    by_page = {}
    for passage in passages:
        by_page.setdefault(passage["page"], set()).update(words(passage["text"]))
    said = words(CITATION.sub(" ", answer))
    asked = words(question)
    spread = {w: sum(w in found for found in by_page.values()) for w in said | asked}

    def support(page):
        return sum((2.0 if w not in asked else 1.0) / spread[w]
                   for w in (said | asked) if w in by_page[page])

    return sorted(by_page, key=lambda page: -support(page))[:limit]


def answer_question(question: str, retriever, config, embed_query) -> dict:
    """Return the answer, the pages it cites, and the passages behind it."""
    system = STRICT_SYSTEM if config.prompt_style == "strict" else OPEN_SYSTEM
    messages = [{"role": "system", "content": system}]

    started = time.perf_counter()
    passages = retriever.search(question, config.top_k, embed_query)
    retrieval_s = time.perf_counter() - started

    messages.extend(build_prompt(question, passages))
    answer, generation_s, usage = llm.chat(
        config.chat_base_url, config.chat_model, messages,
        temperature=config.temperature, max_tokens=config.max_tokens)

    cited = sorted({int(n) for c in CITATION.findall(answer) for n in re.findall(r"\d+", c)})
    retrieved_pages = sorted({chunk["page"] for _, chunk in passages})

    return {
        "question": question,
        "answer": answer,
        "refused": is_refusal(answer),
        "cited_pages": cited,
        "retrieved_pages": retrieved_pages,
        "passages": [
            {"page": chunk["page"], "score": round(score, 4), "text": chunk["text"]}
            for score, chunk in passages
        ],
        "retrieval_s": round(retrieval_s, 3),
        "generation_s": round(generation_s, 3),
        "total_s": round(retrieval_s + generation_s, 3),
        "tokens": usage,
    }
