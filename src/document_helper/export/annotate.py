"""HTML annotation renderer for document display."""

from document_helper.parsers.base import ParsedDocument
from document_helper.compliance.structural import Issue


class AnnotationRenderer:
    """Render documents as annotated HTML."""

    CSS = """
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 20px; line-height: 1.6; }
        .section { margin-bottom: 20px; padding: 15px; border-radius: 8px; }
        .section-ok { background-color: #f0fff0; border-left: 4px solid #28a745; }
        .section-warning { background-color: #fffef0; border-left: 4px solid #ffc107; }
        .section-error { background-color: #fff0f0; border-left: 4px solid #dc3545; }
        .section h1, .section h2, .section h3 { margin-top: 0; }
        .annotation { font-size: 0.85em; padding: 8px; margin-top: 10px; border-radius: 4px; }
        .annotation-warning { background-color: #fff3cd; color: #856404; }
        .annotation-error { background-color: #f8d7da; color: #721c24; }
        .annotation-info { background-color: #d1ecf1; color: #0c5460; }
        .checkmark { color: #28a745; }
    </style>
    """

    def render(self, document: ParsedDocument, issues: list[Issue]) -> str:
        """Render document as annotated HTML."""
        issues_by_location = {}
        for issue in issues:
            loc = issue.location.lower()
            if loc not in issues_by_location:
                issues_by_location[loc] = []
            issues_by_location[loc].append(issue)

        sections_html = []
        for section in document.sections:
            section_issues = issues_by_location.get(section.heading.lower(), [])
            sections_html.append(self._render_section(section, section_issues))

        return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Document Compliance Report</title>
    {self.CSS}
</head>
<body>
    <h1>Document Compliance Report</h1>
    {"".join(sections_html)}
</body>
</html>"""

    def _render_section(self, section, issues: list[Issue]) -> str:
        """Render a single section with annotations."""
        # Determine section status
        if any(i.severity == "error" for i in issues):
            status_class = "section-error"
        elif any(i.severity == "warning" for i in issues):
            status_class = "section-warning"
        else:
            status_class = "section-ok"

        # Build heading
        heading_tag = f"h{min(section.level, 6)}" if section.level > 0 else "h2"
        heading = section.heading or "Untitled Section"

        checkmark = "" if issues else ' <span class="checkmark">✓</span>'

        # Build annotations
        annotations = ""
        for issue in issues:
            annotations += f"""
            <div class="annotation annotation-{issue.severity}">
                <strong>{issue.severity.upper()}:</strong> {issue.description}
                <br><em>Suggested fix:</em> {issue.suggested_fix}
            </div>
            """

        # Build content
        content = section.content.replace("\n", "<br>") if section.content else ""

        return f"""
        <div class="section {status_class}">
            <{heading_tag}>{heading}{checkmark}</{heading_tag}>
            <p>{content}</p>
            {annotations}
        </div>
        """
