"""Tests for PDF parser."""

import tempfile
from pathlib import Path

import fitz  # PyMuPDF

from document_helper.parsers.pdf import PdfParser


def create_test_pdf(path: Path) -> None:
    """Create a test PDF file."""
    doc = fitz.open()
    page = doc.new_page()

    # Add title (larger font = heading)
    page.insert_text((72, 72), "Introduction", fontsize=18)
    page.insert_text((72, 100), "This is the introduction.", fontsize=12)

    page.insert_text((72, 140), "Methods", fontsize=16)
    page.insert_text((72, 168), "The methods section.", fontsize=12)

    doc.save(path)
    doc.close()


def test_parse_extracts_text():
    """Parser extracts text from PDF."""
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
        path = Path(f.name)

    try:
        create_test_pdf(path)

        parser = PdfParser()
        doc = parser.parse_file(path)

        assert doc.format == "pdf"
        assert "Introduction" in doc.raw_text
        assert "Methods" in doc.raw_text
    finally:
        path.unlink()


def test_parse_detects_headings_by_font_size():
    """Parser detects headings by font size."""
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
        path = Path(f.name)

    try:
        create_test_pdf(path)

        parser = PdfParser()
        doc = parser.parse_file(path)

        # Should have detected sections from larger font text
        assert len(doc.sections) >= 1
        assert doc.sections[0].heading == "Introduction"
        assert doc.sections[1].heading == "Methods"
    finally:
        path.unlink()


def test_parse_handles_no_headings():
    """Parser handles PDFs without headings."""
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
        path = Path(f.name)

    try:
        # Create PDF with only small text (below heading threshold)
        doc = fitz.open()
        page = doc.new_page()
        page.insert_text((72, 72), "Just plain text.", fontsize=12)
        doc.save(path)
        doc.close()

        parser = PdfParser()
        parsed = parser.parse_file(path)

        assert len(parsed.sections) == 1
        assert parsed.sections[0].heading == ""
        assert "Just plain text" in parsed.sections[0].content
    finally:
        path.unlink()
