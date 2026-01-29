"""Word document parser."""

from pathlib import Path

from docx import Document

from .base import Section, ParsedDocument


class DocxParser:
    """Parse Word documents into sections."""

    def parse_file(self, path: Path) -> ParsedDocument:
        """Parse a .docx file into a ParsedDocument."""
        try:
            doc = Document(path)
        except Exception as e:
            raise ValueError(f"Failed to parse DOCX file '{path}': {e}") from e

        sections = self._extract_sections(doc)
        raw_text = self._extract_raw_text(doc)

        return ParsedDocument(
            sections=sections,
            raw_text=raw_text,
            format="docx",
            metadata=self._extract_metadata(doc),
        )

    def _extract_sections(self, doc: Document) -> list[Section]:
        """Extract sections based on heading styles."""
        sections = []
        current_heading = ""
        current_level = 0
        current_content: list[str] = []
        current_start = 0
        position = 0

        for para in doc.paragraphs:
            text = para.text.strip()
            para_len = len(text) + 1  # +1 for newline

            if para.style.name.startswith("Heading"):
                # Save previous section if exists
                if current_heading or current_content:
                    sections.append(
                        Section(
                            heading=current_heading,
                            level=current_level,
                            content="\n".join(current_content).strip(),
                            start_pos=current_start,
                            end_pos=position,
                        )
                    )

                # Start new section
                try:
                    current_level = int(para.style.name.replace("Heading ", ""))
                except ValueError:
                    current_level = 1
                current_heading = text
                current_content = []
                current_start = position
            else:
                if text:
                    current_content.append(text)

            position += para_len

        # Don't forget the last section
        if current_heading or current_content:
            sections.append(
                Section(
                    heading=current_heading,
                    level=current_level,
                    content="\n".join(current_content).strip(),
                    start_pos=current_start,
                    end_pos=position,
                )
            )

        # If no sections found, create one with all content
        if not sections:
            all_text = self._extract_raw_text(doc)
            sections.append(
                Section(
                    heading="",
                    level=0,
                    content=all_text,
                    start_pos=0,
                    end_pos=len(all_text),
                )
            )

        return sections

    def _extract_raw_text(self, doc: Document) -> str:
        """Extract all text from document."""
        return "\n".join(para.text for para in doc.paragraphs)

    def _extract_metadata(self, doc: Document) -> dict:
        """Extract document metadata."""
        core = doc.core_properties
        return {
            "title": core.title or "",
            "author": core.author or "",
        }
