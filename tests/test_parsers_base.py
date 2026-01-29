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
