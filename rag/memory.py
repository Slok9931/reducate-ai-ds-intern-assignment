"""Measure how much memory a run actually uses.

The language model does not live in this Python process, so measuring only
this process would report a few hundred megabytes and hide the real cost.
The sampler sums this process plus every model-server process it can see.
"""
import threading
import time

import psutil

SERVER_HINTS = ("ollama", "llama-server", "llama_server")


class MemorySampler:
    def __init__(self, interval: float = 0.25, hints=SERVER_HINTS):
        self.interval = interval
        self.hints = tuple(h.lower() for h in hints)
        self.peak_app = 0.0
        self.peak_server = 0.0
        self._stop = threading.Event()
        self._thread = None
        self._me = psutil.Process()

    def _server_rss_mb(self) -> float:
        total = 0.0
        for proc in psutil.process_iter(["name", "cmdline"]):
            try:
                haystack = " ".join(proc.info.get("cmdline") or []) or proc.info.get("name") or ""
                if any(hint in haystack.lower() for hint in self.hints):
                    total += proc.memory_info().rss
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return total / 1e6

    def _sample(self) -> None:
        while not self._stop.is_set():
            try:
                self.peak_app = max(self.peak_app, self._me.memory_info().rss / 1e6)
            except psutil.NoSuchProcess:
                pass
            self.peak_server = max(self.peak_server, self._server_rss_mb())
            time.sleep(self.interval)

    def __enter__(self):
        self._thread = threading.Thread(target=self._sample, daemon=True)
        self._thread.start()
        return self

    def __exit__(self, *exc):
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=2)

    def report(self) -> dict:
        return {
            "peak_app_mb": round(self.peak_app, 1),
            "peak_model_server_mb": round(self.peak_server, 1),
            "peak_total_mb": round(self.peak_app + self.peak_server, 1),
        }
