"""Parse HTML documents (e.g. SEC EDGAR exhibits) into cleaned plaintext."""

import gzip
import re

from bs4 import BeautifulSoup

from app.schemas import DocId, Document


def load_html(data: bytes, doc_id: DocId) -> Document:
    """Parse an HTML document into cleaned plaintext with transparent gzip handling."""
    if data[:2] == b"\x1f\x8b":
        data = gzip.decompress(data)

    soup = BeautifulSoup(data, "lxml")

    for tag in soup(["script", "style", "head"]):
        tag.decompose()

    text = soup.get_text(separator="\n")

    lines = []
    for line in text.splitlines():
        stripped = re.sub(r"[ \t]+", " ", line).strip()
        lines.append(stripped)

    result = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()
    return Document(doc_id=doc_id, raw_text=result)
