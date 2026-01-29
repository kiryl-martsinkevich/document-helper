"""Base classes for document parsing."""

from dataclasses import dataclass, field


@dataclass
class Section:
    """A section of a document."""

    heading: str
    level: int
    content: str
    start_pos: int
    end_pos: int


@dataclass
class ParsedDocument:
    """A parsed document with extracted sections."""

    sections: list[Section]
    raw_text: str
    format: str
    metadata: dict = field(default_factory=dict)
