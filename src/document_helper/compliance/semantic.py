"""Semantic compliance analyzer using embeddings."""

import math

from document_helper.config import Config
from document_helper.parsers.base import ParsedDocument
from document_helper.embeddings.generator import EmbeddingGenerator
from .structural import Issue


class SemanticAnalyzer:
    """Analyze semantic similarity between template and document sections."""

    def __init__(self, config: Config, similarity_threshold: float = 0.7):
        self.config = config
        self.threshold = similarity_threshold
        self.generator = EmbeddingGenerator(config)

    def analyze(
        self,
        template: ParsedDocument,
        document: ParsedDocument,
    ) -> list[Issue]:
        """Compare semantic content of matching sections."""
        issues: list[Issue] = []

        template_map = {s.heading.lower(): s for s in template.sections}
        doc_map = {s.heading.lower(): s for s in document.sections}

        # Only compare sections that exist in both
        common_headings = set(template_map.keys()) & set(doc_map.keys())

        for heading in common_headings:
            if not heading:  # Skip empty headings
                continue

            template_section = template_map[heading]
            doc_section = doc_map[heading]

            # Skip if either section has no content
            if not template_section.content.strip() or not doc_section.content.strip():
                continue

            similarity = self._compute_similarity(
                template_section.content,
                doc_section.content,
            )

            if similarity < self.threshold:
                issues.append(
                    Issue(
                        location=heading,
                        issue_type="content_mismatch",
                        severity="warning",
                        description=f"Section '{heading}' content differs from template (similarity: {similarity:.2f})",
                        suggested_fix=f"Review and align content with template section",
                        auto_fixable=False,
                    )
                )

        return issues

    def _compute_similarity(self, text1: str, text2: str) -> float:
        """Compute cosine similarity between two texts."""
        embeddings = self.generator.generate([text1])
        embeddings2 = self.generator.generate([text2])

        if not embeddings or not embeddings2:
            return 0.0

        return self._cosine_similarity(embeddings[0], embeddings2[0])

    def _cosine_similarity(
        self, vec1: list[float], vec2: list[float]
    ) -> float:
        """Compute cosine similarity between two vectors."""
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        norm1 = math.sqrt(sum(a * a for a in vec1))
        norm2 = math.sqrt(sum(b * b for b in vec2))

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return dot_product / (norm1 * norm2)
