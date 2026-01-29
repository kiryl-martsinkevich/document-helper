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
