"""Every knob the experiments use lives here.

A run is fully described by a Config, so a result file can say exactly
what produced it. Named presets are the ones used in the report.
"""
from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Config:
    # --- local model servers (OpenAI-compatible HTTP, no cloud, no API key) ---
    chat_base_url: str = os.environ.get("CHAT_BASE_URL", "http://localhost:11434/v1")
    chat_model: str = os.environ.get("CHAT_MODEL", "qwen2.5:3b")
    embed_base_url: str = os.environ.get("EMBED_BASE_URL", "http://localhost:11434/v1")
    embed_model: str = os.environ.get("EMBED_MODEL", "nomic-embed-text")
    # nomic-embed-text expects these task prefixes. Set both to "" if you
    # switch to an embedding model that does not use them (e.g. mxbai).
    embed_doc_prefix: str = "search_document: "
    embed_query_prefix: str = "search_query: "
    temperature: float = 0.0
    max_tokens: int = 300

    # --- chunking (characters, not tokens: keeps the code dependency-free) ---
    chunk_chars: int = 900
    chunk_overlap: int = 180

    # --- retrieval ---
    retrieval: str = "dense"          # dense | bm25 | hybrid
    top_k: int = 5

    # --- prompt ---
    prompt_style: str = "strict"      # strict | open

    def describe(self) -> str:
        return (f"model={self.chat_model} retrieval={self.retrieval} "
                f"chunk={self.chunk_chars}/{self.chunk_overlap} "
                f"prompt={self.prompt_style} top_k={self.top_k}")


# "base" is the starting point. Each other preset changes exactly one thing.
# "hybrid" scored best in docs/EVALUATION.md, so app.py uses it by default.
PRESETS = {
    "base": Config(),
    "hybrid": Config(retrieval="hybrid"),
    "open-prompt": Config(prompt_style="open"),
    "chunk-1200": Config(chunk_chars=1200, chunk_overlap=240),
}


def get(name: str) -> Config:
    if name not in PRESETS:
        raise SystemExit(f"unknown config '{name}'. choose from: {', '.join(PRESETS)}")
    return PRESETS[name]
