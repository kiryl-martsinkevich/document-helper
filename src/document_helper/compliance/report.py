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
