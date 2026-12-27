"""The assistant in a browser: the PDF on the left, questions on the right.

    python web.py              # opens http://127.0.0.1:8000

Standard library only. It listens on this machine alone, and the page loads
nothing from the internet, so it works with the Wi-Fi off.
"""
import argparse
import json
import os
import re
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from rag import answer, config as config_module, index, retrieval

ROOT = os.path.dirname(os.path.abspath(__file__))
PDF = os.path.join(ROOT, "data", "source.pdf")
PAGE = os.path.join(ROOT, "static", "index.html")


def supporting_lines(reply: str, question: str, text: str) -> list:
    """The line of the passage that best supports the answer, plus close neighbours.

    A line must contain something the answer adds beyond the question: for
    "carries 3 credits" that finds "Credits 3", not the course title. Words
    that appear on fewer lines count for more.
    """
    asked = set(retrieval.tokenize(question))
    said = set(retrieval.tokenize(answer.display_text(reply)))
    lines = text.split("\n")
    # A list number such as "3. " is not evidence for the answer "3".
    words = [set(retrieval.tokenize(re.sub(r"^\d+\. ", "", line))) for line in lines]
    spread = {w: sum(w in found for found in words) for w in said}

    def score(found):
        if not found & (said - asked):
            return 0.0
        return sum((0.5 if w in asked else 1.0) / spread[w] for w in found & said)

    scores = [score(found) for found in words]
    first = last = scores.index(max(scores))
    enough = max(scores[first] * 0.7, 0.01)
    while first > 0 and scores[first - 1] >= enough:
        first -= 1
    while last < len(lines) - 1 and scores[last + 1] >= enough:
        last += 1
    return lines[first:last + 1]


class Assistant:
    """Loads the index once and answers one question at a time."""

    def __init__(self, config_name: str):
        self.cfg = config_module.get(config_name)
        embed_documents, self.embed_query = answer.make_embedders(self.cfg)
        chunks, vectors = index.ensure_index(self.cfg, PDF, embed_documents,
                                             index_dir=os.path.join(ROOT, "index"))
        self.retriever = retrieval.make(self.cfg, chunks, vectors)
        self.pages = [(c["page"], " ".join(c["text"].split()).lower()) for c in chunks]
        self.lock = threading.Lock()

    def highlight(self, lines: list, text: str):
        """What the PDF viewer should mark: the quote, plus the text before it if needed.

        "Credits 3" is on many pages and the viewer jumps to the first match, so
        lines above the quote are added until it can only mean one page.
        Returns None when that is not possible, and the page opens unmarked.
        """
        every = text.split("\n")
        start = next(i for i in range(len(every)) if every[i:i + len(lines)] == lines)
        for first in range(start, -1, -1):
            wanted = " ".join(every[first:start + len(lines)]).lower()
            if len({page for page, content in self.pages if wanted in content}) == 1:
                return {"before": " ".join(every[first:start]), "quote": " ".join(lines)}
        return None

    def ask(self, question: str) -> dict:
        with self.lock:
            result = answer.answer_question(question, self.retriever, self.cfg, self.embed_query)
        source = None
        if not result["refused"]:
            page = answer.source_pages(result["answer"], question, result["passages"])[0]
            # A page can have several passages: show the one closest to the answer.
            said = set(retrieval.tokenize(result["answer"]))
            text = max((p["text"] for p in result["passages"] if p["page"] == page),
                       key=lambda text: len(said & set(retrieval.tokenize(text))))
            lines = supporting_lines(result["answer"], question, text)
            source = {"page": page, "quote": " ".join(lines),
                      "highlight": self.highlight(lines, text)}
        return {
            "answer": answer.display_text(result["answer"]),
            "refused": result["refused"],
            "source": source,
            "other_pages": [p for p in result["retrieved_pages"]
                            if not source or p != source["page"]],
            "seconds": result["total_s"],
        }


def make_handler(assistant: Assistant):
    class Handler(BaseHTTPRequestHandler):
        def reply(self, status: int, kind: str, body: bytes, cache: str = "no-store") -> None:
            self.send_response(status)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", cache)
            self.end_headers()
            self.wfile.write(body)

        def reply_json(self, status: int, data: dict) -> None:
            self.reply(status, "application/json", json.dumps(data).encode("utf-8"))

        def do_GET(self) -> None:
            path = self.path.split("?")[0]
            if path == "/":
                with open(PAGE, "rb") as handle:
                    self.reply(200, "text/html; charset=utf-8", handle.read())
            elif path == "/source.pdf":
                with open(PDF, "rb") as handle:
                    self.reply(200, "application/pdf", handle.read(), "max-age=3600")
            else:
                self.reply_json(404, {"error": "not found"})

        def do_POST(self) -> None:
            # Requiring JSON stops other websites from posting here silently.
            if self.path != "/ask" or self.headers.get("Content-Type") != "application/json":
                self.reply_json(404, {"error": "not found"})
                return
            try:
                size = min(int(self.headers.get("Content-Length", 0)), 10_000)
                question = str(json.loads(self.rfile.read(size))["question"]).strip()
            except (ValueError, KeyError, TypeError):
                question = ""
            if not question:
                self.reply_json(400, {"error": "Please type a question."})
                return
            try:
                self.reply_json(200, assistant.ask(question))
            except SystemExit:  # rag/llm.py raises this when Ollama does not answer
                self.reply_json(503, {"error": "The local model is not answering. "
                                               "Check that Ollama is running, then try again."})

        def log_message(self, *args) -> None:
            pass

    return Handler


def main() -> None:
    parser = argparse.ArgumentParser(description="Local document assistant in the browser")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--config", default="hybrid", choices=list(config_module.PRESETS))
    parser.add_argument("--no-browser", action="store_true", help="do not open a browser tab")
    args = parser.parse_args()

    assistant = Assistant(args.config)
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(assistant))
    print("loading the model...")
    assistant.ask("How many credits is this course?")
    url = f"http://127.0.0.1:{args.port}"
    print(f"ready: {url}   (Ctrl+C to stop)")
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print()


if __name__ == "__main__":
    main()
