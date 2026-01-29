"""Embedding generation using LiteLLM."""

import litellm

from document_helper.config import Config


class EmbeddingGenerator:
    """Generate embeddings for text using LiteLLM."""

    def __init__(self, config: Config):
        self.config = config
        self.model = config.embed_model

    def generate(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for a list of texts."""
        if not texts:
            return []

        response = litellm.embedding(model=self.model, input=texts)

        return [item.embedding for item in response.data]

    def chunk_text(
        self,
        text: str,
        chunk_size: int = 500,
        overlap: int = 50,
    ) -> list[str]:
        """Split text into overlapping chunks."""
        if len(text) <= chunk_size:
            return [text]

        chunks = []
        start = 0

        while start < len(text):
            end = start + chunk_size
            chunk = text[start:end]
            chunks.append(chunk)

            start = end - overlap

        return chunks
