"""Parser factory for automatic format detection."""

from pathlib import Path
from typing import Protocol

from .base import ParsedDocument
from .markdown import MarkdownParser
from .docx import DocxParser
from .pdf import PdfParser


class Parser(Protocol):
    """Protocol for document parsers."""

    def parse(self, content: str) -> ParsedDocument: ...
    def parse_file(self, path: Path) -> ParsedDocument: ...


def get_parser(path: Path) -> MarkdownParser | DocxParser | PdfParser:
    """Get appropriate parser for file type."""
    suffix = path.suffix.lower()

    if suffix == ".md":
        return MarkdownParser()
    elif suffix == ".docx":
        return DocxParser()
    elif suffix == ".pdf":
        return PdfParser()
    else:
        raise ValueError(f"Unsupported file format: {suffix}")


def parse_file(path: Path) -> ParsedDocument:
    """Parse a file using the appropriate parser."""
    parser = get_parser(path)

    if isinstance(parser, MarkdownParser):
        content = path.read_text()
        return parser.parse(content)
    else:
        return parser.parse_file(path)
