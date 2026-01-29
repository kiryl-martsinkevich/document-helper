"""Chat prompts for document compliance assistant."""

from document_helper.parsers.base import ParsedDocument
from document_helper.compliance.structural import Issue


def build_system_prompt(
    template: ParsedDocument,
    document: ParsedDocument,
    issues: list[Issue],
) -> str:
    """Build system prompt with full context."""
    template_sections = "\n".join(
        f"- {s.heading} (level {s.level})" for s in template.sections if s.heading
    )

    document_sections = "\n".join(
        f"- {s.heading} (level {s.level})" for s in document.sections if s.heading
    )

    issues_text = "\n".join(
        f"- [{i.severity.upper()}] {i.location}: {i.description}"
        for i in issues
    )

    return f"""You are a document compliance assistant. You help users understand and fix compliance issues between their document and a template.

## Template Structure
{template_sections}

## Document Structure
{document_sections}

## Current Issues
{issues_text if issues else "No issues found."}

## Your Capabilities
1. Explain why sections are flagged
2. Suggest improvements to match template requirements
3. Rewrite sections when asked
4. Answer questions about the template requirements

When suggesting changes, be specific and provide the exact text to use. Always explain your reasoning.
"""


def build_analysis_prompt() -> str:
    """Build prompt for initial compliance analysis explanation."""
    return """Analyze the compliance issues found and provide a brief summary:
1. What are the main structural issues?
2. What content needs attention?
3. What are the recommended next steps?

Keep your response concise and actionable."""
