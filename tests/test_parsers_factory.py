"""Tests for parser factory."""

import tempfile
from pathlib import Path

from document_helper.parsers.factory import get_parser, parse_file


def test_get_parser_for_markdown():
    """Factory returns MarkdownParser for .md files."""
    from document_helper.parsers.markdown import MarkdownParser

    parser = get_parser(Path("doc.md"))
    assert isinstance(parser, MarkdownParser)


def test_get_parser_for_docx():
    """Factory returns DocxParser for .docx files."""
    from document_helper.parsers.docx import DocxParser

    parser = get_parser(Path("doc.docx"))
    assert isinstance(parser, DocxParser)


def test_get_parser_for_pdf():
    """Factory returns PdfParser for .pdf files."""
    from document_helper.parsers.pdf import PdfParser

    parser = get_parser(Path("doc.pdf"))
    assert isinstance(parser, PdfParser)


def test_get_parser_unsupported_format():
    """Factory raises error for unsupported formats."""
    import pytest

    with pytest.raises(ValueError, match="Unsupported"):
        get_parser(Path("doc.txt"))


def test_parse_file_markdown():
    """parse_file handles markdown content."""
    with tempfile.NamedTemporaryFile(
        suffix=".md", delete=False, mode="w"
    ) as f:
        f.write("# Title\n\nContent here.")
        path = Path(f.name)

    try:
        doc = parse_file(path)
        assert doc.format == "markdown"
        assert doc.sections[0].heading == "Title"
    finally:
        path.unlink()
