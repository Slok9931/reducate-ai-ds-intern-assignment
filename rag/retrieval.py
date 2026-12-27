"""Three retrievers over the same chunks: dense, BM25, and a hybrid of both.

The report's ablation is dense vs hybrid, so both are here and share one
search() interface.
"""
import json
import math
import os
import re
from collections import Counter

import numpy as np

STOPWORDS = set("""a an and are as at be by for from has have how i in is it its
of on or that the this to was were what when where which who why will with
does do not no can could should would""".split())


def tokenize(text: str) -> list:
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOPWORDS]


class DenseRetriever:
    """Cosine similarity over sentence embeddings."""

    def __init__(self, chunks: list, vectors: np.ndarray):
        self.chunks = chunks
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        self.vectors = vectors / np.maximum(norms, 1e-9)

    @classmethod
    def build(cls, chunks, embed_fn):
        texts = [c["text"] for c in chunks]
        vectors = np.asarray(embed_fn(texts), dtype="float32")
        return cls(chunks, vectors)

    def search(self, query: str, k: int, embed_fn) -> list:
        q = np.asarray(embed_fn([query])[0], dtype="float32")
        q = q / max(float(np.linalg.norm(q)), 1e-9)
        scores = self.vectors @ q
        order = np.argsort(-scores)[:k]
        return [(float(scores[i]), self.chunks[i]) for i in order]

    def save(self, path: str) -> None:
        np.save(path, self.vectors)

    @classmethod
    def load(cls, chunks, path: str):
        return cls(chunks, np.load(path))


class BM25Retriever:
    """Classic BM25. No dependencies, and strong on exact course codes."""

    def __init__(self, chunks: list, k1: float = 1.5, b: float = 0.75):
        self.chunks = chunks
        self.k1, self.b = k1, b
        self.docs = [tokenize(c["text"]) for c in chunks]
        self.avg_len = sum(len(d) for d in self.docs) / max(len(self.docs), 1)
        df = Counter()
        for doc in self.docs:
            df.update(set(doc))
        n = len(self.docs)
        self.idf = {term: math.log(1 + (n - freq + 0.5) / (freq + 0.5))
                    for term, freq in df.items()}
        self.term_freqs = [Counter(doc) for doc in self.docs]

    def search(self, query: str, k: int) -> list:
        terms = tokenize(query)
        scored = []
        for i, tf in enumerate(self.term_freqs):
            score = 0.0
            length = len(self.docs[i])
            for term in terms:
                if term not in tf:
                    continue
                freq = tf[term]
                score += self.idf.get(term, 0.0) * (
                    freq * (self.k1 + 1) /
                    (freq + self.k1 * (1 - self.b + self.b * length / max(self.avg_len, 1e-9)))
                )
            if score > 0:
                scored.append((score, self.chunks[i]))
        scored.sort(key=lambda pair: -pair[0])
        return scored[:k]


class HybridRetriever:
    """Reciprocal rank fusion of dense and BM25 results.

    RRF is used instead of adding the scores because cosine similarity and
    BM25 live on different scales; only the ranking is comparable.
    """

    def __init__(self, dense: DenseRetriever, bm25: BM25Retriever, rrf_k: int = 60):
        self.dense, self.bm25, self.rrf_k = dense, bm25, rrf_k

    def search(self, query: str, k: int, embed_fn) -> list:
        fused = {}
        for results in (self.dense.search(query, k * 4, embed_fn),
                        self.bm25.search(query, k * 4)):
            for rank, (_, chunk) in enumerate(results):
                fused.setdefault(chunk["id"], [0.0, chunk])
                fused[chunk["id"]][0] += 1.0 / (self.rrf_k + rank + 1)
        ranked = sorted(fused.values(), key=lambda pair: -pair[0])
        return [(score, chunk) for score, chunk in ranked[:k]]


def make(config, chunks: list, vectors) -> object:
    """Return the retriever named in the config."""
    dense = DenseRetriever(chunks, vectors)
    if config.retrieval == "dense":
        return dense
    bm25 = BM25Retriever(chunks)
    if config.retrieval == "bm25":
        return bm25
    return HybridRetriever(dense, bm25)
