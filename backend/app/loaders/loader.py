from app.loaders.html_loader import load_html
from app.loaders.pdf_loader import load_pdf
from app.schemas import DocId, Document


def load_document(data: bytes, filename: str, doc_id: DocId) -> Document:
    """Detect file type by extension and dispatch to the appropriate loader."""
    lower = filename.lower()
    if lower.endswith(".pdf"):
        return load_pdf(data, doc_id)
    return load_html(data, doc_id)
