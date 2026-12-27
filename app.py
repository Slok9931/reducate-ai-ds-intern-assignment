"""The assistant. Ask it anything about the document it was built on.

    python app.py                      # interactive
    python app.py --ask "..."          # one question, then exit
"""
import argparse
import sys

from rag import answer, config as config_module, index, retrieval

DEFAULT_PDF = "data/source.pdf"


def show(result: dict) -> None:
    print("\n" + result["answer"].strip() + "\n")
    if result["refused"]:
        print("(the model found no answer in the document)")
    pages = result["cited_pages"] or result["retrieved_pages"]
    label = "Pages searched: " if result["refused"] else "Pages used: "
    print(label + ", ".join(f"p. {p}" for p in pages))
    print("Passages retrieved:")
    for passage in result["passages"][:3]:
        snippet = passage["text"].replace("\n", " ")[:180]
        print(f"  p. {passage['page']}  score {passage['score']:.2f}  {snippet}...")
    print(f"\n({result['total_s']:.1f}s)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Local document question answering")
    parser.add_argument("--pdf", default=DEFAULT_PDF)
    parser.add_argument("--config", default="hybrid", choices=list(config_module.PRESETS))
    parser.add_argument("--ask", help="ask one question and exit")
    args = parser.parse_args()

    cfg = config_module.get(args.config)
    embed_documents, embed_query = answer.make_embedders(cfg)
    chunks, vectors = index.ensure_index(cfg, args.pdf, embed_documents)
    retriever = retrieval.make(cfg, chunks, vectors)
    print(f"ready: {len(chunks)} passages from {args.pdf} ({cfg.describe()})")

    if args.ask:
        show(answer.answer_question(args.ask, retriever, cfg, embed_query))
        return

    while True:
        try:
            question = input("\nAsk a question (blank to quit): ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if not question:
            return
        show(answer.answer_question(question, retriever, cfg, embed_query))


if __name__ == "__main__":
    sys.exit(main())
