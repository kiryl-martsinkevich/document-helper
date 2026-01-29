"""Tests for PDF export."""

import tempfile
from pathlib import Path

from document_helper.export.pdf import PdfExporter


def test_export_html_to_pdf():
    """Exporter converts HTML to PDF."""
    html = """<!DOCTYPE html>
    <html>
    <head><title>Test</title></head>
    <body><h1>Hello World</h1><p>Content here.</p></body>
    </html>"""

    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
        path = Path(f.name)

    try:
        exporter = PdfExporter()
        exporter.export(html, path)

        assert path.exists()
        assert path.stat().st_size > 0

        # Verify it's a PDF (starts with %PDF)
        with open(path, "rb") as f:
            header = f.read(4)
            assert header == b"%PDF"
    finally:
        path.unlink()
