"""The assistant. Ask it anything about the document it was built on.

    python app.py                      # interactive
    python app.py --ask "..."          # one question, then exit
"""
import argparse
import re
import sys

from rag import answer, config as config_module, index, retrieval

DEFAULT_PDF = "data/source.pdf"


def show(result: dict) -> None:
    # The model's page numbers are not reliable, so they are removed here and
    # the page is worked out from the retrieved passages.
    text = answer.CITATION.sub("", result["answer"])
    text = re.sub(r"[ \t]+([.,;:])", r"\1", text)
    text = re.sub(r"([.!?])\.+", r"\1", text)
    print("\n" + text.strip() + "\n")
    if result["refused"]:
        print("(the model found no answer in the document)")
    if result["refused"]:
        pages, label = result["retrieved_pages"], "Pages searched: "
    else:
        pages = answer.source_pages(result["answer"], result["question"], result["passages"])
        label = "Source page: "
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
