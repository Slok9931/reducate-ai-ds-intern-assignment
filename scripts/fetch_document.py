"""Download the source document and check it is the file we think it is.

The assignment asks for a public document of at least 40 pages. This fetches
it fresh, checks the page count, and prints the hash recorded in results.
"""
import argparse
import hashlib
import os
import urllib.request

from pypdf import PdfReader

URL = ("https://www.cbit.ac.in/wp-content/uploads/2025/08/"
       "BE-AIDS_R22A-I-VIII-Sem-Syllabus-21.08.2025.pdf")
MIN_PAGES = 40


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default=URL)
    parser.add_argument("--out", default="data/source.pdf")
    args = parser.parse_args()

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    request = urllib.request.Request(args.url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=120) as response:
        payload = response.read()
    with open(args.out, "wb") as handle:
        handle.write(payload)

    pages = len(PdfReader(args.out).pages)
    digest = hashlib.sha256(payload).hexdigest()[:16]
    print(f"saved {args.out}  {len(payload)/1e6:.1f} MB  {pages} pages  sha256:{digest}")
    if pages < MIN_PAGES:
        raise SystemExit(f"only {pages} pages, the brief needs at least {MIN_PAGES}")


if __name__ == "__main__":
    main()
