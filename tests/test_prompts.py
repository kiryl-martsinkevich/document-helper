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
