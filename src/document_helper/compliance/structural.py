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
