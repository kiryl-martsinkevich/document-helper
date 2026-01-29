"""Tests for Word document parser."""

import tempfile
from pathlib import Path

from docx import Document
from docx.shared import Pt

from document_helper.parsers.docx import DocxParser


def create_test_docx(path: Path) -> None:
    """Create a test .docx file."""
    doc = Document()

    # Add Heading 1
    h1 = doc.add_heading("Introduction", level=1)
    doc.add_paragraph("This is the introduction content.")

    # Add Heading 2
    doc.add_heading("Methods", level=2)
    doc.add_paragraph("The methods section content.")

    doc.save(path)


def test_parse_extracts_sections():
    """Parser extracts sections from Word document headings."""
    with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as f:
        path = Path(f.name)

    try:
        create_test_docx(path)

        parser = DocxParser()
        doc = parser.parse_file(path)

        assert doc.format == "docx"
        assert len(doc.sections) == 2
        assert doc.sections[0].heading == "Introduction"
        assert doc.sections[0].level == 1
        assert "introduction content" in doc.sections[0].content.lower()
        assert doc.sections[1].heading == "Methods"
        assert doc.sections[1].level == 2
    finally:
        path.unlink()


def test_parse_handles_no_headings():
    """Parser handles documents without headings."""
    with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as f:
        path = Path(f.name)

    try:
        doc = Document()
        doc.add_paragraph("Just plain text without headings.")
        doc.save(path)

        parser = DocxParser()
        parsed = parser.parse_file(path)

        assert len(parsed.sections) == 1
        assert parsed.sections[0].heading == ""
        assert "Just plain text" in parsed.sections[0].content
    finally:
        path.unlink()
