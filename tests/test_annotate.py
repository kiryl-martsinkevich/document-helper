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
