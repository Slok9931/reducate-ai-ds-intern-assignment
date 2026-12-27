"""Build the vector index ahead of time, so the first question is fast.

    python scripts/build_index.py

Safe to interrupt and re-run: it continues from the last saved batch.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rag import answer, config as config_module, index


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", default="data/source.pdf")
    parser.add_argument("--config", default="base", choices=list(config_module.PRESETS))
    parser.add_argument("--budget", type=float, default=None,
                        help="stop after this many seconds and resume next time")
    args = parser.parse_args()

    cfg = config_module.get(args.config)
    embed_documents, _ = answer.make_embedders(cfg)
    result = index.ensure_index(cfg, args.pdf, embed_documents, budget_s=args.budget)
    if result is None:
        raise SystemExit("index not finished; run the same command again to continue")
    chunks, vectors = result
    print(f"index ready: {len(chunks)} chunks, {vectors.shape[1]}-dimensional")


if __name__ == "__main__":
    main()
