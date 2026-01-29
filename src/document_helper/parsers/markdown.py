"""Markdown document parser."""

import re
from .base import Section, ParsedDocument


class MarkdownParser:
    """Parse Markdown documents into sections."""

    HEADING_PATTERN = re.compile(r"^(#{1,6})\s+(.+)$", re.MULTILINE)

    def parse(self, content: str) -> ParsedDocument:
        """Parse markdown content into a ParsedDocument."""
        sections = self._extract_sections(content)

        return ParsedDocument(
            sections=sections,
            raw_text=content,
            format="markdown",
            metadata={},
        )

    def _extract_sections(self, content: str) -> list[Section]:
        """Extract sections based on headings."""
        matches = list(self.HEADING_PATTERN.finditer(content))

        if not matches:
            # No headings - treat entire content as one section
            return [
                Section(
                    heading="",
                    level=0,
                    content=content.strip(),
                    start_pos=0,
                    end_pos=len(content),
                )
            ]

        sections = []
        for i, match in enumerate(matches):
            level = len(match.group(1))
            heading = match.group(2).strip()
            start_pos = match.start()

            # Content ends at next heading or end of document
            if i + 1 < len(matches):
                end_pos = matches[i + 1].start()
            else:
                end_pos = len(content)

            # Extract content after heading line
            heading_end = match.end()
            section_content = content[heading_end:end_pos].strip()

            sections.append(
                Section(
                    heading=heading,
                    level=level,
                    content=section_content,
                    start_pos=start_pos,
                    end_pos=end_pos,
                )
            )

        return sections
