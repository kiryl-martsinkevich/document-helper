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
