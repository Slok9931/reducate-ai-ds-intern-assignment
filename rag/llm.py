"""Client for a local, OpenAI-compatible model server.

Both Ollama and llama.cpp's llama-server expose /v1/chat/completions and
/v1/embeddings, so one code path works for either. Nothing here reaches the
internet: the base URLs point at localhost by default.
"""
import json
import time
import urllib.error
import urllib.request


def _post(url: str, payload: dict, timeout: int = 300) -> dict:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        raise SystemExit(
            f"could not reach the local model server at {url}\n"
            f"  ({exc})\n"
            f"  Is Ollama running? Try:  ollama serve\n"
            f"  And is the model pulled?  ollama pull <model>"
        )


def chat(base_url: str, model: str, messages: list, temperature: float = 0.0,
         max_tokens: int = 300) -> tuple:
    """Return (text, seconds, usage_dict)."""
    started = time.perf_counter()
    out = _post(base_url.rstrip("/") + "/chat/completions", {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "stream": False,
    })
    elapsed = time.perf_counter() - started
    text = out["choices"][0]["message"]["content"].strip()
    return text, elapsed, out.get("usage", {})


def embed(base_url: str, model: str, texts: list, batch_size: int = 32) -> list:
    """Embed a list of strings, in batches, and return a list of vectors."""
    url = base_url.rstrip("/") + "/embeddings"
    vectors = []
    for start in range(0, len(texts), batch_size):
        batch = texts[start:start + batch_size]
        out = _post(url, {"model": model, "input": batch})
        # The API does not promise ordering; sort by the index it returns.
        rows = sorted(out["data"], key=lambda d: d.get("index", 0))
        vectors.extend(row["embedding"] for row in rows)
    return vectors


def wait_until_ready(base_url: str, timeout: int = 120) -> None:
    """Block until the server answers /models, for scripted runs."""
    url = base_url.rstrip("/") + "/models"
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=3):
                return
        except Exception:
            time.sleep(1)
    raise SystemExit(f"model server at {base_url} did not come up within {timeout}s")
