"""Extract text from PDF files using pdfplumber."""

import io

import pdfplumber

from app.schemas import DocId, Document


def load_pdf(data: bytes, doc_id: DocId) -> Document:
    """Extract text from a PDF file, one page at a time."""
    pages: list[str] = []
    with pdfplumber.open(io.BytesIO(data)) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                pages.append(text)

    raw_text = "\n\n".join(pages).strip()
    return Document(doc_id=doc_id, raw_text=raw_text)
