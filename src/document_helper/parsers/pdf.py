"""PDF document parser using PyMuPDF."""

from pathlib import Path

import fitz

from .base import Section, ParsedDocument


class PdfParser:
    """Parse PDF documents into sections."""

    # Font size threshold for heading detection
    HEADING_SIZE_THRESHOLD = 14.0

    def parse_file(self, path: Path) -> ParsedDocument:
        """Parse a PDF file into a ParsedDocument."""
        try:
            doc = fitz.open(path)
        except Exception as e:
            raise ValueError(f"Failed to parse PDF file '{path}': {e}") from e

        try:
            raw_text = self._extract_raw_text(doc)
            sections = self._extract_sections(doc)
            metadata = self._extract_metadata(doc)
        finally:
            doc.close()

        return ParsedDocument(
            sections=sections,
            raw_text=raw_text,
            format="pdf",
            metadata=metadata,
        )

    def _extract_raw_text(self, doc: fitz.Document) -> str:
        """Extract all text from PDF."""
        text_parts = []
        for page in doc:
            text_parts.append(page.get_text())
        return "\n".join(text_parts)

    def _extract_sections(self, doc: fitz.Document) -> list[Section]:
        """Extract sections by detecting headings from font size."""
        sections = []
        current_heading = ""
        current_level = 0
        current_content: list[str] = []
        current_start = 0
        position = 0

        for page in doc:
            blocks = page.get_text("dict")["blocks"]

            for block in blocks:
                if "lines" not in block:
                    continue

                for line in block["lines"]:
                    for span in line["spans"]:
                        text = span["text"].strip()
                        if not text:
                            continue

                        font_size = span["size"]
                        text_len = len(text) + 1

                        if font_size >= self.HEADING_SIZE_THRESHOLD:
                            # This is a heading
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

                            current_heading = text
                            current_level = self._font_size_to_level(font_size)
                            current_content = []
                            current_start = position
                        else:
                            current_content.append(text)

                        position += text_len

        # Save last section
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
            raw_text = self._extract_raw_text(doc)
            sections.append(
                Section(
                    heading="",
                    level=0,
                    content=raw_text,
                    start_pos=0,
                    end_pos=len(raw_text),
                )
            )

        return sections

    def _font_size_to_level(self, size: float) -> int:
        """Convert font size to heading level."""
        if size >= 24:
            return 1
        elif size >= 18:
            return 2
        elif size >= 14:
            return 3
        return 4

    def _extract_metadata(self, doc: fitz.Document) -> dict:
        """Extract PDF metadata."""
        meta = doc.metadata
        return {
            "title": meta.get("title", ""),
            "author": meta.get("author", ""),
        }
