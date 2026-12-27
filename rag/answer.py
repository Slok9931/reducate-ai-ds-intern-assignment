"""Retrieve passages, ask the local model, and keep the page trail.

The answer is only half the output: every answer carries the passages it was
built from, so the page is always visible even when the model forgets to cite.
"""
import re
import time

from . import llm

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

CITATION = re.compile(r"\[p\.?\s*(\d+)\]", re.IGNORECASE)
NOT_FOUND = "NOT_FOUND"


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
    head = answer.strip().upper()[:40]
    return NOT_FOUND in head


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

    cited = sorted({int(p) for p in CITATION.findall(answer)})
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
