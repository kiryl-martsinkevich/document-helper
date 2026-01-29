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
