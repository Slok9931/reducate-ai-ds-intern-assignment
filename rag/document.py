"""PDF -> pages -> chunks, with the page number kept on every chunk.

Page numbers here are the page numbers a PDF reader shows (1-based), so a
citation like [p. 104] lands on the right page when the reader opens the file.
Note that the printed footer number in this document runs about four behind
the PDF page number.
"""
import hashlib
import re
from collections import Counter

from pypdf import PdfReader

# A line that appears on more than this share of pages is a running header
# or footer, not content. Dropping them keeps the chunks about the syllabus.
RUNNING_LINE_SHARE = 0.25


def load_pages(pdf_path: str) -> list:
    """Extract the text of each page."""
    reader = PdfReader(pdf_path)
    return [(page.extract_text() or "") for page in reader.pages]


def strip_running_lines(pages: list) -> list:
    """Remove repeated header/footer lines and bare page numbers."""
    counts = Counter()
    for text in pages:
        for line in {l.strip() for l in text.splitlines() if l.strip()}:
            counts[line] += 1
    cutoff = max(3, int(len(pages) * RUNNING_LINE_SHARE))

    cleaned = []
    for text in pages:
        keep = []
        for line in text.splitlines():
            stripped = line.strip()
            if not stripped:
                continue
            if counts[stripped] > cutoff:
                continue
            if re.fullmatch(r"\d{1,3}", stripped):
                continue
            keep.append(re.sub(r"\s+", " ", stripped))
        cleaned.append("\n".join(keep))
    return cleaned


def chunk_pages(pages: list, chunk_chars: int = 900, overlap: int = 180) -> list:
    """Split each page into overlapping windows that never cross a page break.

    Keeping chunks inside one page is what makes a page citation honest: a
    chunk cannot claim a page it only half came from.
    """
    chunks = []
    for page_no, text in enumerate(pages, start=1):
        text = text.strip()
        if len(text) < 80:
            continue  # cover art, blank pages, a lone table row
        start = 0
        index = 0
        while start < len(text):
            end = min(start + chunk_chars, len(text))
            if end < len(text):
                # end the window on a word boundary so we do not cut a word
                space = text.rfind(" ", start + int(chunk_chars * 0.6), end)
                if space != -1:
                    end = space
            piece = text[start:end].strip()
            if len(piece) >= 80:
                chunks.append({
                    "id": f"p{page_no}c{index}",
                    "page": page_no,
                    "text": piece,
                })
                index += 1
            if end >= len(text):
                break
            start = max(end - overlap, start + 1)
    return chunks


def build_chunks(pdf_path: str, chunk_chars: int, overlap: int) -> list:
    pages = strip_running_lines(load_pages(pdf_path))
    return chunk_pages(pages, chunk_chars, overlap)


def fingerprint(pdf_path: str) -> str:
    """Short hash of the source file, recorded in results for reproducibility."""
    digest = hashlib.sha256()
    with open(pdf_path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()[:16]
