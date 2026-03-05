from app.loaders.html_loader import load_html
from app.loaders.loader import load_document
from app.schemas import DocId


def test_strips_scripts_and_styles():
    html = b"""
    <html>
    <head><title>Test</title></head>
    <body>
      <script>var x = 1;</script>
      <style>.cls { color: red; }</style>
      <p>Visible text here.</p>
    </body>
    </html>
    """
    doc = load_html(html, DocId.BASE)
    assert "var x" not in doc.raw_text
    assert ".cls" not in doc.raw_text
    assert "Visible text here." in doc.raw_text


def test_collapses_whitespace():
    html = b"<html><body><p>  lots   of    spaces  </p></body></html>"
    doc = load_html(html, DocId.BASE)
    assert "lots of spaces" in doc.raw_text


def test_preserves_paragraph_breaks():
    html = b"<html><body><p>First paragraph.</p><p>Second paragraph.</p></body></html>"
    doc = load_html(html, DocId.BASE)
    assert "First paragraph." in doc.raw_text
    assert "Second paragraph." in doc.raw_text


def test_collapses_excessive_blank_lines():
    html = b"<html><body><p>A</p><br><br><br><br><br><p>B</p></body></html>"
    doc = load_html(html, DocId.BASE)
    assert "\n\n\n" not in doc.raw_text


def test_loader_dispatches_html():
    html = b"<html><body><p>Test content.</p></body></html>"
    doc = load_document(html, "agreement.html", DocId.BASE)
    assert "Test content." in doc.raw_text
    assert doc.doc_id == DocId.BASE


def test_loader_dispatches_htm():
    html = b"<html><body><p>HTM content.</p></body></html>"
    doc = load_document(html, "exhibit.htm", DocId.AMENDMENT)
    assert "HTM content." in doc.raw_text
    assert doc.doc_id == DocId.AMENDMENT
