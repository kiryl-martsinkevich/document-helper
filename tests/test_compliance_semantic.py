"""Tests for semantic compliance analyzer."""

from unittest.mock import MagicMock, patch

from document_helper.parsers.base import Section, ParsedDocument
from document_helper.compliance.semantic import SemanticAnalyzer
from document_helper.config import Config


def test_analyze_detects_low_similarity():
    """Analyzer detects sections with low semantic similarity."""
    config = Config(
        llm_model="gpt-4o",
        embed_model="text-embedding-3-small",
        openai_api_key="sk-test",
        anthropic_api_key=None,
    )

    template = ParsedDocument(
        sections=[
            Section("Methods", 2, "Detailed methodology description", 0, 30),
        ],
        raw_text="...",
        format="markdown",
    )

    document = ParsedDocument(
        sections=[
            Section("Methods", 2, "Completely unrelated content", 0, 25),
        ],
        raw_text="...",
        format="markdown",
    )

    with patch(
        "document_helper.compliance.semantic.EmbeddingGenerator"
    ) as MockGenerator:
        mock_gen = MagicMock()
        # Template embedding - vectors pointing in different directions
        # for low cosine similarity
        mock_gen.generate.side_effect = [
            [[1.0, 0.0, 0.0]],  # template
            [[0.0, 1.0, 0.0]],  # document (orthogonal = similarity 0)
        ]
        MockGenerator.return_value = mock_gen

        analyzer = SemanticAnalyzer(config, similarity_threshold=0.7)
        issues = analyzer.analyze(template, document)

        content_issues = [i for i in issues if i.issue_type == "content_mismatch"]
        assert len(content_issues) == 1
        assert "methods" in content_issues[0].location.lower()


def test_analyze_passes_similar_content():
    """Analyzer passes sections with high semantic similarity."""
    config = Config(
        llm_model="gpt-4o",
        embed_model="text-embedding-3-small",
        openai_api_key="sk-test",
        anthropic_api_key=None,
    )

    template = ParsedDocument(
        sections=[
            Section("Methods", 2, "Methodology description", 0, 20),
        ],
        raw_text="...",
        format="markdown",
    )

    document = ParsedDocument(
        sections=[
            Section("Methods", 2, "Methodology description similar", 0, 25),
        ],
        raw_text="...",
        format="markdown",
    )

    with patch(
        "document_helper.compliance.semantic.EmbeddingGenerator"
    ) as MockGenerator:
        mock_gen = MagicMock()
        # Very similar embeddings
        mock_gen.generate.side_effect = [
            [[0.1, 0.2, 0.3]],
            [[0.1, 0.2, 0.31]],
        ]
        MockGenerator.return_value = mock_gen

        analyzer = SemanticAnalyzer(config, similarity_threshold=0.7)
        issues = analyzer.analyze(template, document)

        content_issues = [i for i in issues if i.issue_type == "content_mismatch"]
        assert len(content_issues) == 0
