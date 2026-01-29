# Document Compliance Checker Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a Gradio app that checks documents against templates, highlights compliance issues, generates adopted versions, and provides AI chat for edits.

**Architecture:** Parsers extract sections from PDF/Word/Markdown. Compliance engine compares structure and uses embeddings for semantic similarity. ChromaDB stores template embeddings per session. Gradio UI shows annotated view with chat.

**Tech Stack:** Python 3.11+, UV, Gradio 4.x, LiteLLM, ChromaDB, PyMuPDF, python-docx, WeasyPrint

---

## Task 1: Project Setup

**Files:**
- Create: `pyproject.toml`
- Create: `.env.example`
- Create: `src/document_helper/__init__.py`
- Create: `src/document_helper/config.py`
- Create: `tests/__init__.py`
- Create: `tests/test_config.py`

**Step 1: Create pyproject.toml with UV**

```toml
[project]
name = "document-helper"
version = "0.1.0"
description = "AI-powered document compliance checker"
requires-python = ">=3.11"
dependencies = [
    "gradio>=4.0",
    "litellm>=1.0",
    "chromadb>=0.4",
    "python-dotenv>=1.0",
    "pymupdf>=1.23",
    "python-docx>=1.0",
    "markdown>=3.5",
    "weasyprint>=60.0",
    "beautifulsoup4>=4.12",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0",
    "pytest-cov>=4.0",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["src/document_helper"]

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["src"]
```

**Step 2: Create .env.example**

```bash
# LLM Configuration
LLM_MODEL=gpt-4o

# Embedding Configuration
EMBED_MODEL=text-embedding-3-small

# API Keys
OPENAI_API_KEY=sk-your-key-here
# ANTHROPIC_API_KEY=sk-ant-your-key-here

# Optional: Use Ollama (local)
# LLM_MODEL=ollama/llama3
# EMBED_MODEL=ollama/nomic-embed-text
```

**Step 3: Create src/document_helper/__init__.py**

```python
"""Document Helper - AI-powered document compliance checker."""

__version__ = "0.1.0"
```

**Step 4: Write failing test for config**

Create `tests/__init__.py` (empty file).

Create `tests/test_config.py`:

```python
"""Tests for configuration loading."""

import os
from document_helper.config import Config


def test_config_loads_from_env(monkeypatch):
    """Config loads LLM and embedding settings from environment."""
    monkeypatch.setenv("LLM_MODEL", "gpt-4o")
    monkeypatch.setenv("EMBED_MODEL", "text-embedding-3-small")
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")

    config = Config.from_env()

    assert config.llm_model == "gpt-4o"
    assert config.embed_model == "text-embedding-3-small"
    assert config.openai_api_key == "sk-test"


def test_config_defaults():
    """Config uses defaults when env vars missing."""
    config = Config.from_env()

    assert config.llm_model == "gpt-4o"
    assert config.embed_model == "text-embedding-3-small"
```

**Step 5: Run test to verify it fails**

Run: `cd .worktrees/feature-implementation && uv sync --dev && uv run pytest tests/test_config.py -v`
Expected: FAIL with "ModuleNotFoundError: No module named 'document_helper.config'"

**Step 6: Implement config.py**

Create `src/document_helper/config.py`:

```python
"""Configuration loading from environment variables."""

from dataclasses import dataclass
from os import environ

from dotenv import load_dotenv


@dataclass
class Config:
    """Application configuration."""

    llm_model: str
    embed_model: str
    openai_api_key: str | None
    anthropic_api_key: str | None

    @classmethod
    def from_env(cls) -> "Config":
        """Load configuration from environment variables."""
        load_dotenv()

        return cls(
            llm_model=environ.get("LLM_MODEL", "gpt-4o"),
            embed_model=environ.get("EMBED_MODEL", "text-embedding-3-small"),
            openai_api_key=environ.get("OPENAI_API_KEY"),
            anthropic_api_key=environ.get("ANTHROPIC_API_KEY"),
        )
```

**Step 7: Run tests to verify they pass**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_config.py -v`
Expected: 2 passed

**Step 8: Commit**

```bash
cd .worktrees/feature-implementation
git add -A
git commit -m "feat: project setup with config loading"
```

---

## Task 2: Document Parsing - Base Classes

**Files:**
- Create: `src/document_helper/parsers/__init__.py`
- Create: `src/document_helper/parsers/base.py`
- Create: `tests/test_parsers_base.py`

**Step 1: Write failing test for Section and ParsedDocument**

Create `tests/test_parsers_base.py`:

```python
"""Tests for parser base classes."""

from document_helper.parsers.base import Section, ParsedDocument


def test_section_creation():
    """Section holds heading, level, content, and positions."""
    section = Section(
        heading="Introduction",
        level=1,
        content="This is the introduction.",
        start_pos=0,
        end_pos=25,
    )

    assert section.heading == "Introduction"
    assert section.level == 1
    assert section.content == "This is the introduction."


def test_parsed_document_creation():
    """ParsedDocument holds sections, raw text, and format."""
    sections = [
        Section("Intro", 1, "Content", 0, 10),
    ]
    doc = ParsedDocument(
        sections=sections,
        raw_text="# Intro\nContent",
        format="markdown",
        metadata={"title": "Test"},
    )

    assert len(doc.sections) == 1
    assert doc.format == "markdown"
    assert doc.metadata["title"] == "Test"
```

**Step 2: Run test to verify it fails**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_parsers_base.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Implement base.py**

Create `src/document_helper/parsers/__init__.py`:

```python
"""Document parsers for PDF, Word, and Markdown."""

from .base import Section, ParsedDocument

__all__ = ["Section", "ParsedDocument"]
```

Create `src/document_helper/parsers/base.py`:

```python
"""Base classes for document parsing."""

from dataclasses import dataclass, field


@dataclass
class Section:
    """A section of a document."""

    heading: str
    level: int
    content: str
    start_pos: int
    end_pos: int


@dataclass
class ParsedDocument:
    """A parsed document with extracted sections."""

    sections: list[Section]
    raw_text: str
    format: str
    metadata: dict = field(default_factory=dict)
```

**Step 4: Run tests to verify they pass**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_parsers_base.py -v`
Expected: 2 passed

**Step 5: Commit**

```bash
cd .worktrees/feature-implementation
git add -A
git commit -m "feat: add Section and ParsedDocument base classes"
```

---

## Task 3: Markdown Parser

**Files:**
- Create: `src/document_helper/parsers/markdown.py`
- Create: `tests/test_parsers_markdown.py`

**Step 1: Write failing test for MarkdownParser**

Create `tests/test_parsers_markdown.py`:

```python
"""Tests for Markdown parser."""

from document_helper.parsers.markdown import MarkdownParser


def test_parse_extracts_sections():
    """Parser extracts sections from markdown headings."""
    content = """# Introduction

This is the intro.

## Methods

The methods section.

## Results

The results.
"""
    parser = MarkdownParser()
    doc = parser.parse(content)

    assert doc.format == "markdown"
    assert len(doc.sections) == 3
    assert doc.sections[0].heading == "Introduction"
    assert doc.sections[0].level == 1
    assert "This is the intro" in doc.sections[0].content
    assert doc.sections[1].heading == "Methods"
    assert doc.sections[1].level == 2


def test_parse_handles_no_headings():
    """Parser handles documents without headings."""
    content = "Just plain text without any headings."

    parser = MarkdownParser()
    doc = parser.parse(content)

    assert len(doc.sections) == 1
    assert doc.sections[0].heading == ""
    assert doc.sections[0].level == 0
    assert "Just plain text" in doc.sections[0].content


def test_parse_preserves_raw_text():
    """Parser preserves original raw text."""
    content = "# Title\n\nContent here."

    parser = MarkdownParser()
    doc = parser.parse(content)

    assert doc.raw_text == content
```

**Step 2: Run test to verify it fails**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_parsers_markdown.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Implement markdown.py**

Create `src/document_helper/parsers/markdown.py`:

```python
"""Markdown document parser."""

import re
from .base import Section, ParsedDocument


class MarkdownParser:
    """Parse Markdown documents into sections."""

    HEADING_PATTERN = re.compile(r"^(#{1,6})\s+(.+)$", re.MULTILINE)

    def parse(self, content: str) -> ParsedDocument:
        """Parse markdown content into a ParsedDocument."""
        sections = self._extract_sections(content)

        return ParsedDocument(
            sections=sections,
            raw_text=content,
            format="markdown",
            metadata={},
        )

    def _extract_sections(self, content: str) -> list[Section]:
        """Extract sections based on headings."""
        matches = list(self.HEADING_PATTERN.finditer(content))

        if not matches:
            # No headings - treat entire content as one section
            return [
                Section(
                    heading="",
                    level=0,
                    content=content.strip(),
                    start_pos=0,
                    end_pos=len(content),
                )
            ]

        sections = []
        for i, match in enumerate(matches):
            level = len(match.group(1))
            heading = match.group(2).strip()
            start_pos = match.start()

            # Content ends at next heading or end of document
            if i + 1 < len(matches):
                end_pos = matches[i + 1].start()
            else:
                end_pos = len(content)

            # Extract content after heading line
            heading_end = match.end()
            section_content = content[heading_end:end_pos].strip()

            sections.append(
                Section(
                    heading=heading,
                    level=level,
                    content=section_content,
                    start_pos=start_pos,
                    end_pos=end_pos,
                )
            )

        return sections
```

**Step 4: Update parsers/__init__.py**

```python
"""Document parsers for PDF, Word, and Markdown."""

from .base import Section, ParsedDocument
from .markdown import MarkdownParser

__all__ = ["Section", "ParsedDocument", "MarkdownParser"]
```

**Step 5: Run tests to verify they pass**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_parsers_markdown.py -v`
Expected: 3 passed

**Step 6: Commit**

```bash
cd .worktrees/feature-implementation
git add -A
git commit -m "feat: add Markdown parser"
```

---

## Task 4: Word Document Parser

**Files:**
- Create: `src/document_helper/parsers/docx.py`
- Create: `tests/test_parsers_docx.py`
- Create: `tests/fixtures/sample.docx`

**Step 1: Create test fixture**

Create a simple .docx file for testing (use python-docx to create it programmatically in the test setup).

**Step 2: Write failing test for DocxParser**

Create `tests/test_parsers_docx.py`:

```python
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
```

**Step 3: Run test to verify it fails**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_parsers_docx.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 4: Implement docx.py**

Create `src/document_helper/parsers/docx.py`:

```python
"""Word document parser."""

from pathlib import Path

from docx import Document

from .base import Section, ParsedDocument


class DocxParser:
    """Parse Word documents into sections."""

    def parse_file(self, path: Path) -> ParsedDocument:
        """Parse a .docx file into a ParsedDocument."""
        doc = Document(path)

        sections = self._extract_sections(doc)
        raw_text = self._extract_raw_text(doc)

        return ParsedDocument(
            sections=sections,
            raw_text=raw_text,
            format="docx",
            metadata=self._extract_metadata(doc),
        )

    def _extract_sections(self, doc: Document) -> list[Section]:
        """Extract sections based on heading styles."""
        sections = []
        current_heading = ""
        current_level = 0
        current_content: list[str] = []
        current_start = 0
        position = 0

        for para in doc.paragraphs:
            text = para.text.strip()
            para_len = len(text) + 1  # +1 for newline

            if para.style.name.startswith("Heading"):
                # Save previous section if exists
                if current_heading or current_content:
                    sections.append(
                        Section(
                            heading=current_heading,
                            level=current_level,
                            content="\n".join(current_content).strip(),
                            start_pos=current_start,
                            end_pos=position,
                        )
                    )

                # Start new section
                try:
                    current_level = int(para.style.name.replace("Heading ", ""))
                except ValueError:
                    current_level = 1
                current_heading = text
                current_content = []
                current_start = position
            else:
                if text:
                    current_content.append(text)

            position += para_len

        # Don't forget the last section
        if current_heading or current_content:
            sections.append(
                Section(
                    heading=current_heading,
                    level=current_level,
                    content="\n".join(current_content).strip(),
                    start_pos=current_start,
                    end_pos=position,
                )
            )

        # If no sections found, create one with all content
        if not sections:
            all_text = self._extract_raw_text(doc)
            sections.append(
                Section(
                    heading="",
                    level=0,
                    content=all_text,
                    start_pos=0,
                    end_pos=len(all_text),
                )
            )

        return sections

    def _extract_raw_text(self, doc: Document) -> str:
        """Extract all text from document."""
        return "\n".join(para.text for para in doc.paragraphs)

    def _extract_metadata(self, doc: Document) -> dict:
        """Extract document metadata."""
        core = doc.core_properties
        return {
            "title": core.title or "",
            "author": core.author or "",
        }
```

**Step 5: Update parsers/__init__.py**

```python
"""Document parsers for PDF, Word, and Markdown."""

from .base import Section, ParsedDocument
from .markdown import MarkdownParser
from .docx import DocxParser

__all__ = ["Section", "ParsedDocument", "MarkdownParser", "DocxParser"]
```

**Step 6: Run tests to verify they pass**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_parsers_docx.py -v`
Expected: 2 passed

**Step 7: Commit**

```bash
cd .worktrees/feature-implementation
git add -A
git commit -m "feat: add Word document parser"
```

---

## Task 5: PDF Parser

**Files:**
- Create: `src/document_helper/parsers/pdf.py`
- Create: `tests/test_parsers_pdf.py`

**Step 1: Write failing test for PdfParser**

Create `tests/test_parsers_pdf.py`:

```python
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
    finally:
        path.unlink()
```

**Step 2: Run test to verify it fails**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_parsers_pdf.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Implement pdf.py**

Create `src/document_helper/parsers/pdf.py`:

```python
"""PDF document parser using PyMuPDF."""

from pathlib import Path

import fitz

from .base import Section, ParsedDocument


class PdfParser:
    """Parse PDF documents into sections."""

    # Font size threshold for heading detection
    HEADING_SIZE_THRESHOLD = 14.0

    def parse_file(self, path: Path) -> ParsedDocument:
        """Parse a PDF file into a ParsedDocument."""
        doc = fitz.open(path)

        try:
            raw_text = self._extract_raw_text(doc)
            sections = self._extract_sections(doc)
            metadata = self._extract_metadata(doc)
        finally:
            doc.close()

        return ParsedDocument(
            sections=sections,
            raw_text=raw_text,
            format="pdf",
            metadata=metadata,
        )

    def _extract_raw_text(self, doc: fitz.Document) -> str:
        """Extract all text from PDF."""
        text_parts = []
        for page in doc:
            text_parts.append(page.get_text())
        return "\n".join(text_parts)

    def _extract_sections(self, doc: fitz.Document) -> list[Section]:
        """Extract sections by detecting headings from font size."""
        sections = []
        current_heading = ""
        current_level = 0
        current_content: list[str] = []
        current_start = 0
        position = 0

        for page in doc:
            blocks = page.get_text("dict")["blocks"]

            for block in blocks:
                if "lines" not in block:
                    continue

                for line in block["lines"]:
                    for span in line["spans"]:
                        text = span["text"].strip()
                        if not text:
                            continue

                        font_size = span["size"]
                        text_len = len(text) + 1

                        if font_size >= self.HEADING_SIZE_THRESHOLD:
                            # This is a heading
                            if current_heading or current_content:
                                sections.append(
                                    Section(
                                        heading=current_heading,
                                        level=current_level,
                                        content="\n".join(current_content).strip(),
                                        start_pos=current_start,
                                        end_pos=position,
                                    )
                                )

                            current_heading = text
                            current_level = self._font_size_to_level(font_size)
                            current_content = []
                            current_start = position
                        else:
                            current_content.append(text)

                        position += text_len

        # Save last section
        if current_heading or current_content:
            sections.append(
                Section(
                    heading=current_heading,
                    level=current_level,
                    content="\n".join(current_content).strip(),
                    start_pos=current_start,
                    end_pos=position,
                )
            )

        # If no sections found, create one with all content
        if not sections:
            raw_text = self._extract_raw_text(doc)
            sections.append(
                Section(
                    heading="",
                    level=0,
                    content=raw_text,
                    start_pos=0,
                    end_pos=len(raw_text),
                )
            )

        return sections

    def _font_size_to_level(self, size: float) -> int:
        """Convert font size to heading level."""
        if size >= 24:
            return 1
        elif size >= 18:
            return 2
        elif size >= 14:
            return 3
        return 4

    def _extract_metadata(self, doc: fitz.Document) -> dict:
        """Extract PDF metadata."""
        meta = doc.metadata
        return {
            "title": meta.get("title", ""),
            "author": meta.get("author", ""),
        }
```

**Step 4: Update parsers/__init__.py**

```python
"""Document parsers for PDF, Word, and Markdown."""

from .base import Section, ParsedDocument
from .markdown import MarkdownParser
from .docx import DocxParser
from .pdf import PdfParser

__all__ = ["Section", "ParsedDocument", "MarkdownParser", "DocxParser", "PdfParser"]
```

**Step 5: Run tests to verify they pass**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_parsers_pdf.py -v`
Expected: 2 passed

**Step 6: Commit**

```bash
cd .worktrees/feature-implementation
git add -A
git commit -m "feat: add PDF parser"
```

---

## Task 6: Parser Factory

**Files:**
- Create: `src/document_helper/parsers/factory.py`
- Create: `tests/test_parsers_factory.py`

**Step 1: Write failing test for parser factory**

Create `tests/test_parsers_factory.py`:

```python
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
```

**Step 2: Run test to verify it fails**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_parsers_factory.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Implement factory.py**

Create `src/document_helper/parsers/factory.py`:

```python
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
```

**Step 4: Update parsers/__init__.py**

```python
"""Document parsers for PDF, Word, and Markdown."""

from .base import Section, ParsedDocument
from .markdown import MarkdownParser
from .docx import DocxParser
from .pdf import PdfParser
from .factory import get_parser, parse_file

__all__ = [
    "Section",
    "ParsedDocument",
    "MarkdownParser",
    "DocxParser",
    "PdfParser",
    "get_parser",
    "parse_file",
]
```

**Step 5: Run tests to verify they pass**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_parsers_factory.py -v`
Expected: 5 passed

**Step 6: Commit**

```bash
cd .worktrees/feature-implementation
git add -A
git commit -m "feat: add parser factory for auto format detection"
```

---

## Task 7: Embedding Generator

**Files:**
- Create: `src/document_helper/embeddings/__init__.py`
- Create: `src/document_helper/embeddings/generator.py`
- Create: `tests/test_embeddings.py`

**Step 1: Write failing test for embedding generator**

Create `tests/test_embeddings.py`:

```python
"""Tests for embedding generator."""

from unittest.mock import patch, MagicMock

from document_helper.embeddings.generator import EmbeddingGenerator
from document_helper.config import Config


def test_generate_embeddings():
    """Generator creates embeddings via LiteLLM."""
    config = Config(
        llm_model="gpt-4o",
        embed_model="text-embedding-3-small",
        openai_api_key="sk-test",
        anthropic_api_key=None,
    )

    generator = EmbeddingGenerator(config)

    with patch("document_helper.embeddings.generator.litellm") as mock_litellm:
        mock_response = MagicMock()
        mock_response.data = [
            MagicMock(embedding=[0.1, 0.2, 0.3]),
            MagicMock(embedding=[0.4, 0.5, 0.6]),
        ]
        mock_litellm.embedding.return_value = mock_response

        embeddings = generator.generate(["text 1", "text 2"])

        assert len(embeddings) == 2
        assert embeddings[0] == [0.1, 0.2, 0.3]
        mock_litellm.embedding.assert_called_once()


def test_chunk_text():
    """Generator chunks text with overlap."""
    config = Config(
        llm_model="gpt-4o",
        embed_model="text-embedding-3-small",
        openai_api_key="sk-test",
        anthropic_api_key=None,
    )

    generator = EmbeddingGenerator(config)

    text = "a" * 1000
    chunks = generator.chunk_text(text, chunk_size=300, overlap=50)

    assert len(chunks) > 1
    assert all(len(c) <= 300 for c in chunks)
```

**Step 2: Run test to verify it fails**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_embeddings.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Implement generator.py**

Create `src/document_helper/embeddings/__init__.py`:

```python
"""Embedding generation and storage."""

from .generator import EmbeddingGenerator

__all__ = ["EmbeddingGenerator"]
```

Create `src/document_helper/embeddings/generator.py`:

```python
"""Embedding generation using LiteLLM."""

import litellm

from document_helper.config import Config


class EmbeddingGenerator:
    """Generate embeddings for text using LiteLLM."""

    def __init__(self, config: Config):
        self.config = config
        self.model = config.embed_model

    def generate(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for a list of texts."""
        if not texts:
            return []

        response = litellm.embedding(model=self.model, input=texts)

        return [item.embedding for item in response.data]

    def chunk_text(
        self,
        text: str,
        chunk_size: int = 500,
        overlap: int = 50,
    ) -> list[str]:
        """Split text into overlapping chunks."""
        if len(text) <= chunk_size:
            return [text]

        chunks = []
        start = 0

        while start < len(text):
            end = start + chunk_size
            chunk = text[start:end]
            chunks.append(chunk)

            start = end - overlap

        return chunks
```

**Step 4: Run tests to verify they pass**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_embeddings.py -v`
Expected: 2 passed

**Step 5: Commit**

```bash
cd .worktrees/feature-implementation
git add -A
git commit -m "feat: add embedding generator with chunking"
```

---

## Task 8: ChromaDB Vector Store

**Files:**
- Create: `src/document_helper/embeddings/store.py`
- Create: `tests/test_store.py`

**Step 1: Write failing test for vector store**

Create `tests/test_store.py`:

```python
"""Tests for ChromaDB vector store."""

from document_helper.embeddings.store import VectorStore


def test_store_and_query():
    """Store adds documents and query returns similar ones."""
    store = VectorStore()

    # Add documents with embeddings
    store.add(
        ids=["doc1", "doc2", "doc3"],
        texts=["Introduction to Python", "Methods for testing", "Results analysis"],
        embeddings=[
            [0.1, 0.2, 0.3],
            [0.4, 0.5, 0.6],
            [0.7, 0.8, 0.9],
        ],
        metadatas=[
            {"section": "intro"},
            {"section": "methods"},
            {"section": "results"},
        ],
    )

    # Query with embedding similar to first doc
    results = store.query(
        query_embedding=[0.1, 0.2, 0.31],
        n_results=1,
    )

    assert len(results["ids"][0]) == 1
    assert results["ids"][0][0] == "doc1"


def test_clear():
    """Clear removes all documents."""
    store = VectorStore()

    store.add(
        ids=["doc1"],
        texts=["Test"],
        embeddings=[[0.1, 0.2, 0.3]],
        metadatas=[{}],
    )

    store.clear()

    results = store.query(
        query_embedding=[0.1, 0.2, 0.3],
        n_results=1,
    )

    assert len(results["ids"][0]) == 0
```

**Step 2: Run test to verify it fails**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_store.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Implement store.py**

Create `src/document_helper/embeddings/store.py`:

```python
"""ChromaDB vector store for document embeddings."""

import chromadb
from chromadb.config import Settings


class VectorStore:
    """In-memory vector store using ChromaDB."""

    def __init__(self, collection_name: str = "documents"):
        self.client = chromadb.Client(Settings(anonymized_telemetry=False))
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},
        )

    def add(
        self,
        ids: list[str],
        texts: list[str],
        embeddings: list[list[float]],
        metadatas: list[dict] | None = None,
    ) -> None:
        """Add documents to the store."""
        self.collection.add(
            ids=ids,
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas or [{} for _ in ids],
        )

    def query(
        self,
        query_embedding: list[float],
        n_results: int = 5,
        where: dict | None = None,
    ) -> dict:
        """Query for similar documents."""
        return self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where,
        )

    def clear(self) -> None:
        """Remove all documents from the store."""
        self.client.delete_collection(self.collection.name)
        self.collection = self.client.get_or_create_collection(
            name=self.collection.name,
            metadata={"hnsw:space": "cosine"},
        )
```

**Step 4: Update embeddings/__init__.py**

```python
"""Embedding generation and storage."""

from .generator import EmbeddingGenerator
from .store import VectorStore

__all__ = ["EmbeddingGenerator", "VectorStore"]
```

**Step 5: Run tests to verify they pass**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_store.py -v`
Expected: 2 passed

**Step 6: Commit**

```bash
cd .worktrees/feature-implementation
git add -A
git commit -m "feat: add ChromaDB vector store"
```

---

## Task 9: Structural Compliance Analyzer

**Files:**
- Create: `src/document_helper/compliance/__init__.py`
- Create: `src/document_helper/compliance/structural.py`
- Create: `tests/test_compliance_structural.py`

**Step 1: Write failing test for structural analyzer**

Create `tests/test_compliance_structural.py`:

```python
"""Tests for structural compliance analyzer."""

from document_helper.parsers.base import Section, ParsedDocument
from document_helper.compliance.structural import StructuralAnalyzer, Issue


def test_detect_missing_sections():
    """Analyzer detects sections in template but not document."""
    template = ParsedDocument(
        sections=[
            Section("Introduction", 1, "...", 0, 10),
            Section("Methods", 2, "...", 10, 20),
            Section("Results", 2, "...", 20, 30),
        ],
        raw_text="...",
        format="markdown",
    )

    document = ParsedDocument(
        sections=[
            Section("Introduction", 1, "...", 0, 10),
            Section("Results", 2, "...", 10, 20),
        ],
        raw_text="...",
        format="markdown",
    )

    analyzer = StructuralAnalyzer()
    issues = analyzer.analyze(template, document)

    missing_issues = [i for i in issues if i.issue_type == "missing_section"]
    assert len(missing_issues) == 1
    assert "Methods" in missing_issues[0].description


def test_detect_wrong_order():
    """Analyzer detects sections in wrong order."""
    template = ParsedDocument(
        sections=[
            Section("Introduction", 1, "...", 0, 10),
            Section("Methods", 2, "...", 10, 20),
            Section("Results", 2, "...", 20, 30),
        ],
        raw_text="...",
        format="markdown",
    )

    document = ParsedDocument(
        sections=[
            Section("Introduction", 1, "...", 0, 10),
            Section("Results", 2, "...", 10, 20),
            Section("Methods", 2, "...", 20, 30),
        ],
        raw_text="...",
        format="markdown",
    )

    analyzer = StructuralAnalyzer()
    issues = analyzer.analyze(template, document)

    order_issues = [i for i in issues if i.issue_type == "wrong_order"]
    assert len(order_issues) >= 1


def test_detect_level_mismatch():
    """Analyzer detects heading level mismatches."""
    template = ParsedDocument(
        sections=[
            Section("Introduction", 1, "...", 0, 10),
        ],
        raw_text="...",
        format="markdown",
    )

    document = ParsedDocument(
        sections=[
            Section("Introduction", 2, "...", 0, 10),
        ],
        raw_text="...",
        format="markdown",
    )

    analyzer = StructuralAnalyzer()
    issues = analyzer.analyze(template, document)

    level_issues = [i for i in issues if i.issue_type == "level_mismatch"]
    assert len(level_issues) == 1
```

**Step 2: Run test to verify it fails**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_compliance_structural.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Implement structural.py**

Create `src/document_helper/compliance/__init__.py`:

```python
"""Compliance analysis components."""

from .structural import StructuralAnalyzer, Issue

__all__ = ["StructuralAnalyzer", "Issue"]
```

Create `src/document_helper/compliance/structural.py`:

```python
"""Structural compliance analyzer."""

from dataclasses import dataclass

from document_helper.parsers.base import ParsedDocument


@dataclass
class Issue:
    """A compliance issue found during analysis."""

    location: str
    issue_type: str
    severity: str
    description: str
    suggested_fix: str
    auto_fixable: bool


class StructuralAnalyzer:
    """Analyze structural compliance between template and document."""

    def analyze(
        self,
        template: ParsedDocument,
        document: ParsedDocument,
    ) -> list[Issue]:
        """Compare document structure against template."""
        issues: list[Issue] = []

        template_headings = [s.heading.lower() for s in template.sections]
        doc_headings = [s.heading.lower() for s in document.sections]
        template_map = {s.heading.lower(): s for s in template.sections}
        doc_map = {s.heading.lower(): s for s in document.sections}

        # Check for missing sections
        for heading in template_headings:
            if heading and heading not in doc_headings:
                issues.append(
                    Issue(
                        location=heading,
                        issue_type="missing_section",
                        severity="error",
                        description=f"Missing required section: {template_map[heading].heading}",
                        suggested_fix=f"Add section: {template_map[heading].heading}",
                        auto_fixable=True,
                    )
                )

        # Check for wrong order
        common = [h for h in template_headings if h in doc_headings]
        doc_common_order = [h for h in doc_headings if h in common]
        template_common_order = [h for h in template_headings if h in common]

        if doc_common_order != template_common_order:
            issues.append(
                Issue(
                    location="document",
                    issue_type="wrong_order",
                    severity="warning",
                    description="Sections are in wrong order compared to template",
                    suggested_fix=f"Reorder sections to: {', '.join(template_common_order)}",
                    auto_fixable=True,
                )
            )

        # Check for level mismatches
        for heading in common:
            template_level = template_map[heading].level
            doc_level = doc_map[heading].level

            if template_level != doc_level:
                issues.append(
                    Issue(
                        location=heading,
                        issue_type="level_mismatch",
                        severity="info",
                        description=f"Section '{heading}' is level {doc_level}, expected {template_level}",
                        suggested_fix=f"Change heading level to {template_level}",
                        auto_fixable=True,
                    )
                )

        return issues
```

**Step 4: Run tests to verify they pass**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_compliance_structural.py -v`
Expected: 3 passed

**Step 5: Commit**

```bash
cd .worktrees/feature-implementation
git add -A
git commit -m "feat: add structural compliance analyzer"
```

---

## Task 10: Semantic Compliance Analyzer

**Files:**
- Create: `src/document_helper/compliance/semantic.py`
- Create: `tests/test_compliance_semantic.py`

**Step 1: Write failing test for semantic analyzer**

Create `tests/test_compliance_semantic.py`:

```python
"""Tests for semantic compliance analyzer."""

from unittest.mock import MagicMock, patch

from document_helper.parsers.base import Section, ParsedDocument
from document_helper.compliance.semantic import SemanticAnalyzer
from document_helper.config import Config


def test_analyze_detects_low_similarity():
    """Analyzer detects sections with low semantic similarity."""
    config = Config(
        llm_model="gpt-4o",
        embed_model="text-embedding-3-small",
        openai_api_key="sk-test",
        anthropic_api_key=None,
    )

    template = ParsedDocument(
        sections=[
            Section("Methods", 2, "Detailed methodology description", 0, 30),
        ],
        raw_text="...",
        format="markdown",
    )

    document = ParsedDocument(
        sections=[
            Section("Methods", 2, "Completely unrelated content", 0, 25),
        ],
        raw_text="...",
        format="markdown",
    )

    with patch(
        "document_helper.compliance.semantic.EmbeddingGenerator"
    ) as MockGenerator:
        mock_gen = MagicMock()
        # Template embedding
        mock_gen.generate.side_effect = [
            [[0.1, 0.2, 0.3]],  # template
            [[0.9, 0.8, 0.7]],  # document (very different)
        ]
        MockGenerator.return_value = mock_gen

        analyzer = SemanticAnalyzer(config, similarity_threshold=0.7)
        issues = analyzer.analyze(template, document)

        content_issues = [i for i in issues if i.issue_type == "content_mismatch"]
        assert len(content_issues) == 1
        assert "Methods" in content_issues[0].location


def test_analyze_passes_similar_content():
    """Analyzer passes sections with high semantic similarity."""
    config = Config(
        llm_model="gpt-4o",
        embed_model="text-embedding-3-small",
        openai_api_key="sk-test",
        anthropic_api_key=None,
    )

    template = ParsedDocument(
        sections=[
            Section("Methods", 2, "Methodology description", 0, 20),
        ],
        raw_text="...",
        format="markdown",
    )

    document = ParsedDocument(
        sections=[
            Section("Methods", 2, "Methodology description similar", 0, 25),
        ],
        raw_text="...",
        format="markdown",
    )

    with patch(
        "document_helper.compliance.semantic.EmbeddingGenerator"
    ) as MockGenerator:
        mock_gen = MagicMock()
        # Very similar embeddings
        mock_gen.generate.side_effect = [
            [[0.1, 0.2, 0.3]],
            [[0.1, 0.2, 0.31]],
        ]
        MockGenerator.return_value = mock_gen

        analyzer = SemanticAnalyzer(config, similarity_threshold=0.7)
        issues = analyzer.analyze(template, document)

        content_issues = [i for i in issues if i.issue_type == "content_mismatch"]
        assert len(content_issues) == 0
```

**Step 2: Run test to verify it fails**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_compliance_semantic.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Implement semantic.py**

Create `src/document_helper/compliance/semantic.py`:

```python
"""Semantic compliance analyzer using embeddings."""

import math

from document_helper.config import Config
from document_helper.parsers.base import ParsedDocument
from document_helper.embeddings.generator import EmbeddingGenerator
from .structural import Issue


class SemanticAnalyzer:
    """Analyze semantic similarity between template and document sections."""

    def __init__(self, config: Config, similarity_threshold: float = 0.7):
        self.config = config
        self.threshold = similarity_threshold
        self.generator = EmbeddingGenerator(config)

    def analyze(
        self,
        template: ParsedDocument,
        document: ParsedDocument,
    ) -> list[Issue]:
        """Compare semantic content of matching sections."""
        issues: list[Issue] = []

        template_map = {s.heading.lower(): s for s in template.sections}
        doc_map = {s.heading.lower(): s for s in document.sections}

        # Only compare sections that exist in both
        common_headings = set(template_map.keys()) & set(doc_map.keys())

        for heading in common_headings:
            if not heading:  # Skip empty headings
                continue

            template_section = template_map[heading]
            doc_section = doc_map[heading]

            # Skip if either section has no content
            if not template_section.content.strip() or not doc_section.content.strip():
                continue

            similarity = self._compute_similarity(
                template_section.content,
                doc_section.content,
            )

            if similarity < self.threshold:
                issues.append(
                    Issue(
                        location=heading,
                        issue_type="content_mismatch",
                        severity="warning",
                        description=f"Section '{heading}' content differs from template (similarity: {similarity:.2f})",
                        suggested_fix=f"Review and align content with template section",
                        auto_fixable=False,
                    )
                )

        return issues

    def _compute_similarity(self, text1: str, text2: str) -> float:
        """Compute cosine similarity between two texts."""
        embeddings = self.generator.generate([text1])
        embeddings2 = self.generator.generate([text2])

        if not embeddings or not embeddings2:
            return 0.0

        return self._cosine_similarity(embeddings[0], embeddings2[0])

    def _cosine_similarity(
        self, vec1: list[float], vec2: list[float]
    ) -> float:
        """Compute cosine similarity between two vectors."""
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        norm1 = math.sqrt(sum(a * a for a in vec1))
        norm2 = math.sqrt(sum(b * b for b in vec2))

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return dot_product / (norm1 * norm2)
```

**Step 4: Update compliance/__init__.py**

```python
"""Compliance analysis components."""

from .structural import StructuralAnalyzer, Issue
from .semantic import SemanticAnalyzer

__all__ = ["StructuralAnalyzer", "SemanticAnalyzer", "Issue"]
```

**Step 5: Run tests to verify they pass**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_compliance_semantic.py -v`
Expected: 2 passed

**Step 6: Commit**

```bash
cd .worktrees/feature-implementation
git add -A
git commit -m "feat: add semantic compliance analyzer"
```

---

## Task 11: Compliance Report

**Files:**
- Create: `src/document_helper/compliance/report.py`
- Create: `tests/test_compliance_report.py`

**Step 1: Write failing test for compliance report**

Create `tests/test_compliance_report.py`:

```python
"""Tests for compliance report generation."""

from unittest.mock import patch, MagicMock

from document_helper.parsers.base import Section, ParsedDocument
from document_helper.compliance.report import ComplianceChecker, ComplianceReport
from document_helper.config import Config


def test_generate_report():
    """Checker generates complete compliance report."""
    config = Config(
        llm_model="gpt-4o",
        embed_model="text-embedding-3-small",
        openai_api_key="sk-test",
        anthropic_api_key=None,
    )

    template = ParsedDocument(
        sections=[
            Section("Introduction", 1, "Intro content", 0, 20),
            Section("Methods", 2, "Methods content", 20, 40),
        ],
        raw_text="...",
        format="markdown",
    )

    document = ParsedDocument(
        sections=[
            Section("Introduction", 1, "Intro content", 0, 20),
        ],
        raw_text="...",
        format="markdown",
    )

    with patch(
        "document_helper.compliance.semantic.EmbeddingGenerator"
    ) as MockGenerator:
        mock_gen = MagicMock()
        mock_gen.generate.return_value = [[0.1, 0.2, 0.3]]
        MockGenerator.return_value = mock_gen

        checker = ComplianceChecker(config)
        report = checker.check(template, document)

        assert isinstance(report, ComplianceReport)
        assert len(report.issues) >= 1  # At least missing Methods
        assert report.overall_status in ["pass", "needs_review", "fail"]


def test_report_status_fail():
    """Report status is fail when errors present."""
    from document_helper.compliance.structural import Issue

    report = ComplianceReport(
        issues=[
            Issue("test", "missing_section", "error", "...", "...", True),
        ],
        structural_score=0.5,
        semantic_score=1.0,
    )

    assert report.overall_status == "fail"


def test_report_status_needs_review():
    """Report status is needs_review when only warnings."""
    from document_helper.compliance.structural import Issue

    report = ComplianceReport(
        issues=[
            Issue("test", "content_mismatch", "warning", "...", "...", False),
        ],
        structural_score=1.0,
        semantic_score=0.6,
    )

    assert report.overall_status == "needs_review"


def test_report_status_pass():
    """Report status is pass when no issues."""
    report = ComplianceReport(
        issues=[],
        structural_score=1.0,
        semantic_score=0.9,
    )

    assert report.overall_status == "pass"
```

**Step 2: Run test to verify it fails**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_compliance_report.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Implement report.py**

Create `src/document_helper/compliance/report.py`:

```python
"""Compliance report generation."""

from dataclasses import dataclass, field

from document_helper.config import Config
from document_helper.parsers.base import ParsedDocument
from .structural import StructuralAnalyzer, Issue
from .semantic import SemanticAnalyzer


@dataclass
class ComplianceReport:
    """Complete compliance analysis report."""

    issues: list[Issue]
    structural_score: float
    semantic_score: float

    @property
    def overall_status(self) -> str:
        """Determine overall compliance status."""
        has_errors = any(i.severity == "error" for i in self.issues)
        has_warnings = any(i.severity == "warning" for i in self.issues)

        if has_errors:
            return "fail"
        elif has_warnings:
            return "needs_review"
        return "pass"


class ComplianceChecker:
    """Run all compliance checks and generate report."""

    def __init__(self, config: Config):
        self.config = config
        self.structural = StructuralAnalyzer()
        self.semantic = SemanticAnalyzer(config)

    def check(
        self,
        template: ParsedDocument,
        document: ParsedDocument,
    ) -> ComplianceReport:
        """Run all compliance checks."""
        structural_issues = self.structural.analyze(template, document)
        semantic_issues = self.semantic.analyze(template, document)

        all_issues = structural_issues + semantic_issues

        structural_score = self._calculate_structural_score(template, document)
        semantic_score = self._calculate_semantic_score(semantic_issues, template)

        return ComplianceReport(
            issues=all_issues,
            structural_score=structural_score,
            semantic_score=semantic_score,
        )

    def _calculate_structural_score(
        self,
        template: ParsedDocument,
        document: ParsedDocument,
    ) -> float:
        """Calculate structural compliance score (0-1)."""
        if not template.sections:
            return 1.0

        template_headings = {s.heading.lower() for s in template.sections if s.heading}
        doc_headings = {s.heading.lower() for s in document.sections if s.heading}

        if not template_headings:
            return 1.0

        matches = len(template_headings & doc_headings)
        return matches / len(template_headings)

    def _calculate_semantic_score(
        self,
        semantic_issues: list[Issue],
        template: ParsedDocument,
    ) -> float:
        """Calculate semantic compliance score (0-1)."""
        sections_with_content = [s for s in template.sections if s.content.strip()]

        if not sections_with_content:
            return 1.0

        issues_count = len(semantic_issues)
        return max(0, 1 - (issues_count / len(sections_with_content)))
```

**Step 4: Update compliance/__init__.py**

```python
"""Compliance analysis components."""

from .structural import StructuralAnalyzer, Issue
from .semantic import SemanticAnalyzer
from .report import ComplianceReport, ComplianceChecker

__all__ = [
    "StructuralAnalyzer",
    "SemanticAnalyzer",
    "Issue",
    "ComplianceReport",
    "ComplianceChecker",
]
```

**Step 5: Run tests to verify they pass**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_compliance_report.py -v`
Expected: 4 passed

**Step 6: Commit**

```bash
cd .worktrees/feature-implementation
git add -A
git commit -m "feat: add compliance report and checker"
```

---

## Task 12: LLM Client

**Files:**
- Create: `src/document_helper/llm/__init__.py`
- Create: `src/document_helper/llm/client.py`
- Create: `tests/test_llm_client.py`

**Step 1: Write failing test for LLM client**

Create `tests/test_llm_client.py`:

```python
"""Tests for LLM client."""

from unittest.mock import patch, MagicMock

from document_helper.llm.client import LLMClient
from document_helper.config import Config


def test_chat_sends_messages():
    """Client sends messages via LiteLLM."""
    config = Config(
        llm_model="gpt-4o",
        embed_model="text-embedding-3-small",
        openai_api_key="sk-test",
        anthropic_api_key=None,
    )

    with patch("document_helper.llm.client.litellm") as mock_litellm:
        mock_response = MagicMock()
        mock_response.choices = [
            MagicMock(message=MagicMock(content="Hello!"))
        ]
        mock_litellm.completion.return_value = mock_response

        client = LLMClient(config)
        response = client.chat(
            messages=[{"role": "user", "content": "Hi"}],
            system_prompt="You are helpful.",
        )

        assert response == "Hello!"
        mock_litellm.completion.assert_called_once()


def test_chat_includes_system_prompt():
    """Client includes system prompt in messages."""
    config = Config(
        llm_model="gpt-4o",
        embed_model="text-embedding-3-small",
        openai_api_key="sk-test",
        anthropic_api_key=None,
    )

    with patch("document_helper.llm.client.litellm") as mock_litellm:
        mock_response = MagicMock()
        mock_response.choices = [
            MagicMock(message=MagicMock(content="Response"))
        ]
        mock_litellm.completion.return_value = mock_response

        client = LLMClient(config)
        client.chat(
            messages=[{"role": "user", "content": "Hi"}],
            system_prompt="Be concise.",
        )

        call_args = mock_litellm.completion.call_args
        messages = call_args.kwargs["messages"]
        assert messages[0]["role"] == "system"
        assert messages[0]["content"] == "Be concise."
```

**Step 2: Run test to verify it fails**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_llm_client.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Implement client.py**

Create `src/document_helper/llm/__init__.py`:

```python
"""LLM integration components."""

from .client import LLMClient

__all__ = ["LLMClient"]
```

Create `src/document_helper/llm/client.py`:

```python
"""LLM client using LiteLLM."""

import litellm

from document_helper.config import Config


class LLMClient:
    """Chat client using LiteLLM for multi-provider support."""

    def __init__(self, config: Config):
        self.config = config
        self.model = config.llm_model

    def chat(
        self,
        messages: list[dict],
        system_prompt: str | None = None,
    ) -> str:
        """Send messages and get response."""
        full_messages = []

        if system_prompt:
            full_messages.append({"role": "system", "content": system_prompt})

        full_messages.extend(messages)

        response = litellm.completion(
            model=self.model,
            messages=full_messages,
        )

        return response.choices[0].message.content
```

**Step 4: Run tests to verify they pass**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_llm_client.py -v`
Expected: 2 passed

**Step 5: Commit**

```bash
cd .worktrees/feature-implementation
git add -A
git commit -m "feat: add LLM client with LiteLLM"
```

---

## Task 13: Chat Prompts

**Files:**
- Create: `src/document_helper/llm/prompts.py`
- Create: `tests/test_prompts.py`

**Step 1: Write failing test for prompts**

Create `tests/test_prompts.py`:

```python
"""Tests for chat prompts."""

from document_helper.llm.prompts import build_system_prompt, build_analysis_prompt
from document_helper.parsers.base import Section, ParsedDocument
from document_helper.compliance.structural import Issue


def test_build_system_prompt():
    """System prompt includes template and document context."""
    template = ParsedDocument(
        sections=[Section("Intro", 1, "...", 0, 10)],
        raw_text="# Intro\n...",
        format="markdown",
    )

    document = ParsedDocument(
        sections=[Section("Intro", 1, "Content", 0, 10)],
        raw_text="# Intro\nContent",
        format="markdown",
    )

    issues = [
        Issue("Intro", "content_mismatch", "warning", "Low similarity", "Fix", False),
    ]

    prompt = build_system_prompt(template, document, issues)

    assert "template" in prompt.lower()
    assert "Intro" in prompt
    assert "content_mismatch" in prompt or "warning" in prompt.lower()


def test_build_analysis_prompt():
    """Analysis prompt asks for compliance explanation."""
    prompt = build_analysis_prompt()

    assert "compliance" in prompt.lower() or "template" in prompt.lower()
```

**Step 2: Run test to verify it fails**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_prompts.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Implement prompts.py**

Create `src/document_helper/llm/prompts.py`:

```python
"""Chat prompts for document compliance assistant."""

from document_helper.parsers.base import ParsedDocument
from document_helper.compliance.structural import Issue


def build_system_prompt(
    template: ParsedDocument,
    document: ParsedDocument,
    issues: list[Issue],
) -> str:
    """Build system prompt with full context."""
    template_sections = "\n".join(
        f"- {s.heading} (level {s.level})" for s in template.sections if s.heading
    )

    document_sections = "\n".join(
        f"- {s.heading} (level {s.level})" for s in document.sections if s.heading
    )

    issues_text = "\n".join(
        f"- [{i.severity.upper()}] {i.location}: {i.description}"
        for i in issues
    )

    return f"""You are a document compliance assistant. You help users understand and fix compliance issues between their document and a template.

## Template Structure
{template_sections}

## Document Structure
{document_sections}

## Current Issues
{issues_text if issues else "No issues found."}

## Your Capabilities
1. Explain why sections are flagged
2. Suggest improvements to match template requirements
3. Rewrite sections when asked
4. Answer questions about the template requirements

When suggesting changes, be specific and provide the exact text to use. Always explain your reasoning.
"""


def build_analysis_prompt() -> str:
    """Build prompt for initial compliance analysis explanation."""
    return """Analyze the compliance issues found and provide a brief summary:
1. What are the main structural issues?
2. What content needs attention?
3. What are the recommended next steps?

Keep your response concise and actionable."""
```

**Step 4: Update llm/__init__.py**

```python
"""LLM integration components."""

from .client import LLMClient
from .prompts import build_system_prompt, build_analysis_prompt

__all__ = ["LLMClient", "build_system_prompt", "build_analysis_prompt"]
```

**Step 5: Run tests to verify they pass**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_prompts.py -v`
Expected: 2 passed

**Step 6: Commit**

```bash
cd .worktrees/feature-implementation
git add -A
git commit -m "feat: add chat prompts for compliance assistant"
```

---

## Task 14: HTML Annotation Renderer

**Files:**
- Create: `src/document_helper/export/__init__.py`
- Create: `src/document_helper/export/annotate.py`
- Create: `tests/test_annotate.py`

**Step 1: Write failing test for annotation renderer**

Create `tests/test_annotate.py`:

```python
"""Tests for HTML annotation renderer."""

from document_helper.parsers.base import Section, ParsedDocument
from document_helper.compliance.structural import Issue
from document_helper.export.annotate import AnnotationRenderer


def test_render_annotated_html():
    """Renderer produces HTML with highlighted issues."""
    document = ParsedDocument(
        sections=[
            Section("Introduction", 1, "Good content here.", 0, 30),
            Section("Methods", 2, "Missing details.", 30, 50),
        ],
        raw_text="...",
        format="markdown",
    )

    issues = [
        Issue("methods", "content_mismatch", "warning", "Low similarity", "Fix", False),
    ]

    renderer = AnnotationRenderer()
    html = renderer.render(document, issues)

    assert "<html>" in html or "<!DOCTYPE" in html.lower() or "<div" in html
    assert "Introduction" in html
    assert "Methods" in html
    assert "warning" in html.lower() or "annotation-warning" in html


def test_render_with_no_issues():
    """Renderer handles documents with no issues."""
    document = ParsedDocument(
        sections=[
            Section("Introduction", 1, "Content", 0, 20),
        ],
        raw_text="...",
        format="markdown",
    )

    renderer = AnnotationRenderer()
    html = renderer.render(document, [])

    assert "Introduction" in html
```

**Step 2: Run test to verify it fails**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_annotate.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Implement annotate.py**

Create `src/document_helper/export/__init__.py`:

```python
"""Export components for PDF and Markdown."""

from .annotate import AnnotationRenderer

__all__ = ["AnnotationRenderer"]
```

Create `src/document_helper/export/annotate.py`:

```python
"""HTML annotation renderer for document display."""

from document_helper.parsers.base import ParsedDocument
from document_helper.compliance.structural import Issue


class AnnotationRenderer:
    """Render documents as annotated HTML."""

    CSS = """
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 20px; line-height: 1.6; }
        .section { margin-bottom: 20px; padding: 15px; border-radius: 8px; }
        .section-ok { background-color: #f0fff0; border-left: 4px solid #28a745; }
        .section-warning { background-color: #fffef0; border-left: 4px solid #ffc107; }
        .section-error { background-color: #fff0f0; border-left: 4px solid #dc3545; }
        .section h1, .section h2, .section h3 { margin-top: 0; }
        .annotation { font-size: 0.85em; padding: 8px; margin-top: 10px; border-radius: 4px; }
        .annotation-warning { background-color: #fff3cd; color: #856404; }
        .annotation-error { background-color: #f8d7da; color: #721c24; }
        .annotation-info { background-color: #d1ecf1; color: #0c5460; }
        .checkmark { color: #28a745; }
    </style>
    """

    def render(self, document: ParsedDocument, issues: list[Issue]) -> str:
        """Render document as annotated HTML."""
        issues_by_location = {}
        for issue in issues:
            loc = issue.location.lower()
            if loc not in issues_by_location:
                issues_by_location[loc] = []
            issues_by_location[loc].append(issue)

        sections_html = []
        for section in document.sections:
            section_issues = issues_by_location.get(section.heading.lower(), [])
            sections_html.append(self._render_section(section, section_issues))

        return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Document Compliance Report</title>
    {self.CSS}
</head>
<body>
    <h1>Document Compliance Report</h1>
    {"".join(sections_html)}
</body>
</html>"""

    def _render_section(self, section, issues: list[Issue]) -> str:
        """Render a single section with annotations."""
        # Determine section status
        if any(i.severity == "error" for i in issues):
            status_class = "section-error"
        elif any(i.severity == "warning" for i in issues):
            status_class = "section-warning"
        else:
            status_class = "section-ok"

        # Build heading
        heading_tag = f"h{min(section.level, 6)}" if section.level > 0 else "h2"
        heading = section.heading or "Untitled Section"

        checkmark = "" if issues else ' <span class="checkmark">✓</span>'

        # Build annotations
        annotations = ""
        for issue in issues:
            annotations += f"""
            <div class="annotation annotation-{issue.severity}">
                <strong>{issue.severity.upper()}:</strong> {issue.description}
                <br><em>Suggested fix:</em> {issue.suggested_fix}
            </div>
            """

        # Build content
        content = section.content.replace("\n", "<br>") if section.content else ""

        return f"""
        <div class="section {status_class}">
            <{heading_tag}>{heading}{checkmark}</{heading_tag}>
            <p>{content}</p>
            {annotations}
        </div>
        """
```

**Step 4: Run tests to verify they pass**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_annotate.py -v`
Expected: 2 passed

**Step 5: Commit**

```bash
cd .worktrees/feature-implementation
git add -A
git commit -m "feat: add HTML annotation renderer"
```

---

## Task 15: PDF Export

**Files:**
- Create: `src/document_helper/export/pdf.py`
- Create: `tests/test_export_pdf.py`

**Step 1: Write failing test for PDF export**

Create `tests/test_export_pdf.py`:

```python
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
```

**Step 2: Run test to verify it fails**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_export_pdf.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Implement pdf.py**

Create `src/document_helper/export/pdf.py`:

```python
"""PDF export using WeasyPrint."""

from pathlib import Path

from weasyprint import HTML


class PdfExporter:
    """Export HTML to PDF."""

    def export(self, html: str, output_path: Path) -> None:
        """Convert HTML to PDF and save to path."""
        HTML(string=html).write_pdf(output_path)

    def export_bytes(self, html: str) -> bytes:
        """Convert HTML to PDF and return bytes."""
        return HTML(string=html).write_pdf()
```

**Step 4: Update export/__init__.py**

```python
"""Export components for PDF and Markdown."""

from .annotate import AnnotationRenderer
from .pdf import PdfExporter

__all__ = ["AnnotationRenderer", "PdfExporter"]
```

**Step 5: Run tests to verify they pass**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_export_pdf.py -v`
Expected: 1 passed

**Step 6: Commit**

```bash
cd .worktrees/feature-implementation
git add -A
git commit -m "feat: add PDF export with WeasyPrint"
```

---

## Task 16: Markdown Export

**Files:**
- Create: `src/document_helper/export/markdown.py`
- Create: `tests/test_export_markdown.py`

**Step 1: Write failing test for Markdown export**

Create `tests/test_export_markdown.py`:

```python
"""Tests for Markdown export."""

from document_helper.parsers.base import Section, ParsedDocument
from document_helper.compliance.structural import Issue
from document_helper.export.markdown import MarkdownExporter


def test_export_with_annotations():
    """Exporter includes annotations as HTML comments."""
    document = ParsedDocument(
        sections=[
            Section("Introduction", 1, "Content here.", 0, 20),
            Section("Methods", 2, "Method details.", 20, 40),
        ],
        raw_text="...",
        format="markdown",
    )

    issues = [
        Issue("methods", "content_mismatch", "warning", "Low similarity", "Fix", False),
    ]

    exporter = MarkdownExporter()
    md = exporter.export(document, issues, include_annotations=True)

    assert "# Introduction" in md
    assert "## Methods" in md
    assert "<!--" in md  # Annotation as comment
    assert "warning" in md.lower()


def test_export_clean():
    """Exporter produces clean markdown without annotations."""
    document = ParsedDocument(
        sections=[
            Section("Introduction", 1, "Content here.", 0, 20),
        ],
        raw_text="...",
        format="markdown",
    )

    issues = [
        Issue("introduction", "content_mismatch", "warning", "...", "...", False),
    ]

    exporter = MarkdownExporter()
    md = exporter.export(document, issues, include_annotations=False)

    assert "# Introduction" in md
    assert "<!--" not in md
```

**Step 2: Run test to verify it fails**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_export_markdown.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Implement markdown.py**

Create `src/document_helper/export/markdown.py`:

```python
"""Markdown export for documents."""

from document_helper.parsers.base import ParsedDocument
from document_helper.compliance.structural import Issue


class MarkdownExporter:
    """Export documents to Markdown format."""

    def export(
        self,
        document: ParsedDocument,
        issues: list[Issue],
        include_annotations: bool = True,
    ) -> str:
        """Export document to Markdown string."""
        issues_by_location = {}
        for issue in issues:
            loc = issue.location.lower()
            if loc not in issues_by_location:
                issues_by_location[loc] = []
            issues_by_location[loc].append(issue)

        parts = []
        for section in document.sections:
            section_issues = issues_by_location.get(section.heading.lower(), [])
            parts.append(
                self._render_section(section, section_issues, include_annotations)
            )

        return "\n\n".join(parts)

    def _render_section(
        self,
        section,
        issues: list[Issue],
        include_annotations: bool,
    ) -> str:
        """Render a section to Markdown."""
        lines = []

        # Heading
        if section.heading:
            prefix = "#" * max(1, section.level)
            lines.append(f"{prefix} {section.heading}")

        # Annotations (as HTML comments)
        if include_annotations and issues:
            for issue in issues:
                lines.append(
                    f"<!-- {issue.severity.upper()}: {issue.description} -->"
                )

        # Content
        if section.content:
            lines.append("")
            lines.append(section.content)

        return "\n".join(lines)
```

**Step 4: Update export/__init__.py**

```python
"""Export components for PDF and Markdown."""

from .annotate import AnnotationRenderer
from .pdf import PdfExporter
from .markdown import MarkdownExporter

__all__ = ["AnnotationRenderer", "PdfExporter", "MarkdownExporter"]
```

**Step 5: Run tests to verify they pass**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_export_markdown.py -v`
Expected: 2 passed

**Step 6: Commit**

```bash
cd .worktrees/feature-implementation
git add -A
git commit -m "feat: add Markdown export"
```

---

## Task 17: Gradio App - Basic Structure

**Files:**
- Create: `src/document_helper/app.py`
- Create: `tests/test_app.py`

**Step 1: Write failing test for app creation**

Create `tests/test_app.py`:

```python
"""Tests for Gradio app."""

from document_helper.app import create_app


def test_create_app():
    """App creates Gradio Blocks interface."""
    import gradio as gr

    app = create_app()

    assert isinstance(app, gr.Blocks)
```

**Step 2: Run test to verify it fails**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_app.py -v`
Expected: FAIL with "ModuleNotFoundError" or "cannot import name 'create_app'"

**Step 3: Implement app.py (basic structure)**

Create `src/document_helper/app.py`:

```python
"""Gradio UI for document compliance checker."""

import tempfile
from pathlib import Path

import gradio as gr

from document_helper.config import Config
from document_helper.parsers import parse_file
from document_helper.compliance import ComplianceChecker, ComplianceReport, Issue
from document_helper.llm import LLMClient, build_system_prompt
from document_helper.export import AnnotationRenderer, PdfExporter, MarkdownExporter


class AppState:
    """Session state for the app."""

    def __init__(self):
        self.config = Config.from_env()
        self.template = None
        self.document = None
        self.report: ComplianceReport | None = None
        self.chat_history: list[dict] = []


def create_app() -> gr.Blocks:
    """Create the Gradio app."""
    state = AppState()
    renderer = AnnotationRenderer()
    pdf_exporter = PdfExporter()
    md_exporter = MarkdownExporter()

    def analyze(template_file, document_file):
        """Analyze document against template."""
        if not template_file or not document_file:
            return "<p>Please upload both template and document.</p>", None

        try:
            state.template = parse_file(Path(template_file.name))
            state.document = parse_file(Path(document_file.name))

            checker = ComplianceChecker(state.config)
            state.report = checker.check(state.template, state.document)

            html = renderer.render(state.document, state.report.issues)

            status = f"Status: {state.report.overall_status.upper()} | "
            status += f"Structural: {state.report.structural_score:.0%} | "
            status += f"Semantic: {state.report.semantic_score:.0%}"

            return html, status
        except Exception as e:
            return f"<p>Error: {str(e)}</p>", "Error during analysis"

    def chat(message, history):
        """Handle chat messages."""
        if not state.template or not state.document or not state.report:
            return "Please upload and analyze documents first."

        try:
            client = LLMClient(state.config)
            system_prompt = build_system_prompt(
                state.template,
                state.document,
                state.report.issues,
            )

            messages = []
            for h in history:
                messages.append({"role": "user", "content": h[0]})
                if h[1]:
                    messages.append({"role": "assistant", "content": h[1]})
            messages.append({"role": "user", "content": message})

            response = client.chat(messages, system_prompt)
            return response
        except Exception as e:
            return f"Error: {str(e)}"

    def export_pdf():
        """Export annotated document as PDF."""
        if not state.document or not state.report:
            return None

        html = renderer.render(state.document, state.report.issues)

        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
            path = Path(f.name)

        pdf_exporter.export(html, path)
        return str(path)

    def export_markdown():
        """Export document as Markdown."""
        if not state.document or not state.report:
            return None

        md = md_exporter.export(
            state.document,
            state.report.issues,
            include_annotations=True,
        )

        with tempfile.NamedTemporaryFile(
            suffix=".md", delete=False, mode="w"
        ) as f:
            f.write(md)
            return f.name

    with gr.Blocks(title="Document Compliance Checker") as app:
        gr.Markdown("# Document Compliance Checker")
        gr.Markdown("Upload a template and document to check compliance.")

        with gr.Row():
            template_input = gr.File(label="Upload Template", file_types=[".pdf", ".docx", ".md"])
            document_input = gr.File(label="Upload Document", file_types=[".pdf", ".docx", ".md"])

        analyze_btn = gr.Button("Analyze", variant="primary")

        status_text = gr.Textbox(label="Status", interactive=False)

        annotated_view = gr.HTML(label="Annotated Document")

        with gr.Row():
            pdf_btn = gr.Button("Export PDF")
            md_btn = gr.Button("Export Markdown")

        pdf_output = gr.File(label="PDF Download", visible=False)
        md_output = gr.File(label="Markdown Download", visible=False)

        gr.Markdown("## Chat")
        chatbot = gr.ChatInterface(
            chat,
            examples=[
                "What are the main issues?",
                "How can I fix the Methods section?",
                "Rewrite the introduction to match the template.",
            ],
        )

        # Wire up events
        analyze_btn.click(
            analyze,
            inputs=[template_input, document_input],
            outputs=[annotated_view, status_text],
        )

        pdf_btn.click(
            export_pdf,
            outputs=[pdf_output],
        ).then(
            lambda: gr.update(visible=True),
            outputs=[pdf_output],
        )

        md_btn.click(
            export_markdown,
            outputs=[md_output],
        ).then(
            lambda: gr.update(visible=True),
            outputs=[md_output],
        )

    return app


def main():
    """Run the app."""
    app = create_app()
    app.launch()


if __name__ == "__main__":
    main()
```

**Step 4: Run tests to verify they pass**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/test_app.py -v`
Expected: 1 passed

**Step 5: Commit**

```bash
cd .worktrees/feature-implementation
git add -A
git commit -m "feat: add Gradio app with all components"
```

---

## Task 18: Run All Tests and Final Verification

**Step 1: Run all tests**

Run: `cd .worktrees/feature-implementation && uv run pytest tests/ -v --tb=short`
Expected: All tests pass

**Step 2: Test app starts**

Run: `cd .worktrees/feature-implementation && timeout 5 uv run python -c "from document_helper.app import create_app; app = create_app(); print('App created successfully')" || true`
Expected: "App created successfully"

**Step 3: Commit any fixes**

If any tests fail, fix and commit.

**Step 4: Final commit**

```bash
cd .worktrees/feature-implementation
git add -A
git commit -m "chore: final verification and cleanup" --allow-empty
```

---

## Task 19: Create Entry Point and README

**Files:**
- Modify: `pyproject.toml` (add script entry point)
- Create: `README.md`

**Step 1: Add entry point to pyproject.toml**

Add to `pyproject.toml`:

```toml
[project.scripts]
document-helper = "document_helper.app:main"
```

**Step 2: Create README.md**

```markdown
# Document Compliance Checker

AI-powered tool to check document compliance against templates.

## Setup

```bash
# Clone and install
uv sync

# Copy environment config
cp .env.example .env
# Edit .env with your API keys
```

## Usage

```bash
# Run the app
uv run document-helper

# Or directly
uv run python -m document_helper.app
```

## Features

- Upload PDF, Word, or Markdown documents
- Structural compliance checking (sections, order, headings)
- Semantic similarity analysis using embeddings
- Annotated document view with highlighted issues
- AI chat for explaining issues and suggesting fixes
- Export to PDF or Markdown

## Configuration

Set in `.env`:

- `LLM_MODEL` - LiteLLM model name (default: gpt-4o)
- `EMBED_MODEL` - Embedding model (default: text-embedding-3-small)
- `OPENAI_API_KEY` - OpenAI API key
- `ANTHROPIC_API_KEY` - Anthropic API key (optional)

For Ollama:
```
LLM_MODEL=ollama/llama3
EMBED_MODEL=ollama/nomic-embed-text
```

## Development

```bash
# Run tests
uv run pytest

# Run with coverage
uv run pytest --cov=document_helper
```
```

**Step 3: Commit**

```bash
cd .worktrees/feature-implementation
git add -A
git commit -m "docs: add README and entry point"
```

---

## Summary

This plan implements the document compliance checker in 19 tasks:

1. **Tasks 1-6**: Project setup and document parsers (MD, DOCX, PDF)
2. **Tasks 7-8**: Embedding generation and ChromaDB vector store
3. **Tasks 9-11**: Compliance analysis (structural, semantic, report)
4. **Tasks 12-13**: LLM client and chat prompts
5. **Tasks 14-16**: Export (HTML annotations, PDF, Markdown)
6. **Tasks 17-19**: Gradio app, testing, and documentation

Each task follows TDD: write failing test → implement → verify → commit.
