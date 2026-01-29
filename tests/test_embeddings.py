"""Tests for embedding generator."""

from unittest.mock import patch, MagicMock

from document_helper.embeddings.generator import EmbeddingGenerator
from document_helper.config import Config


def test_generate_embeddings():
    """Generator creates embeddings via LiteLLM."""
    config = Config(
        llm_model="gpt-4o",
        embed_model="text-embedding-3-small",
        openai_api_key="sk-test",
        anthropic_api_key=None,
    )

    generator = EmbeddingGenerator(config)

    with patch("document_helper.embeddings.generator.litellm") as mock_litellm:
        mock_response = MagicMock()
        mock_response.data = [
            MagicMock(embedding=[0.1, 0.2, 0.3]),
            MagicMock(embedding=[0.4, 0.5, 0.6]),
        ]
        mock_litellm.embedding.return_value = mock_response

        embeddings = generator.generate(["text 1", "text 2"])

        assert len(embeddings) == 2
        assert embeddings[0] == [0.1, 0.2, 0.3]
        mock_litellm.embedding.assert_called_once()


def test_chunk_text():
    """Generator chunks text with overlap."""
    config = Config(
        llm_model="gpt-4o",
        embed_model="text-embedding-3-small",
        openai_api_key="sk-test",
        anthropic_api_key=None,
    )

    generator = EmbeddingGenerator(config)

    text = "a" * 1000
    chunks = generator.chunk_text(text, chunk_size=300, overlap=50)

    assert len(chunks) > 1
    assert all(len(c) <= 300 for c in chunks)
