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
