"""Build (once) and load the vector index for the document.

Embedding a 233-page PDF takes a minute or two on a laptop, so the work is
saved to disk and resumed if it is interrupted: re-run the script and it
continues from the last saved batch instead of starting over.
"""
import os
import time

import numpy as np

from . import document


def paths(config, index_dir: str = "index") -> tuple:
    stem = os.path.join(index_dir, f"chunks_{config.chunk_chars}_{config.chunk_overlap}")
    model = config.embed_model.replace(":", "-").replace("/", "-")
    return stem + ".jsonl", f"{stem}_{model}.npy"


def ensure_index(config, pdf_path: str, embed_documents, index_dir: str = "index",
                 batch_size: int = 24, budget_s: float = None, log=print):
    """Return (chunks, vectors), building and caching them if needed.

    With budget_s set, embedding stops cleanly between batches and returns
    None, so a long build can be spread over several sittings: run again and
    it continues. The caller decides what to do with an unfinished index.
    """
    chunks_file, vectors_file = paths(config, index_dir)
    partial_file = vectors_file + ".partial.npy"

    if os.path.exists(chunks_file) and os.path.exists(vectors_file):
        log(f"index: reusing {vectors_file}")
        return _load_chunks(chunks_file), np.load(vectors_file)

    if os.path.exists(chunks_file):
        chunks = _load_chunks(chunks_file)
    else:
        log(f"index: chunking {pdf_path} at {config.chunk_chars} chars / {config.chunk_overlap} overlap")
        chunks = document.build_chunks(pdf_path, config.chunk_chars, config.chunk_overlap)
        os.makedirs(index_dir, exist_ok=True)
        with open(chunks_file, "w", encoding="utf-8") as handle:
            for chunk in chunks:
                handle.write(_json(chunk) + "\n")
        log(f"index: {len(chunks)} chunks")

    done = 0
    vectors = []
    if os.path.exists(partial_file):
        done_vectors = np.load(partial_file)
        done = len(done_vectors)
        vectors = list(done_vectors)
        log(f"index: resuming at chunk {done}")

    started = time.time()
    for start in range(done, len(chunks), batch_size):
        batch = [c["text"] for c in chunks[start:start + batch_size]]
        vectors.extend(embed_documents(batch))
        np.save(partial_file, np.asarray(vectors, dtype="float32"))
        log(f"index: embedded {len(vectors)}/{len(chunks)}")
        if budget_s and time.time() - started > budget_s:
            log("index: stopping early, re-run the same command to continue")
            return None

    array = np.asarray(vectors, dtype="float32")
    np.save(vectors_file, array)
    if os.path.exists(partial_file):
        os.remove(partial_file)
    return chunks, array


def _load_chunks(path: str) -> list:
    import json
    with open(path, encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def _json(obj) -> str:
    import json
    return json.dumps(obj)
