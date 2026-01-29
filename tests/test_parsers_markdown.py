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
