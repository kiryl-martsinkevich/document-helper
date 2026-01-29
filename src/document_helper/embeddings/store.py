"""ChromaDB vector store for document embeddings."""

import chromadb
from chromadb.config import Settings


class VectorStore:
    """In-memory vector store using ChromaDB."""

    def __init__(self, collection_name: str = "documents"):
        self.client = chromadb.Client(Settings(anonymized_telemetry=False))
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},
        )

    def add(
        self,
        ids: list[str],
        texts: list[str],
        embeddings: list[list[float]],
        metadatas: list[dict] | None = None,
    ) -> None:
        """Add documents to the store."""
        # ChromaDB requires non-empty metadata dicts or None
        # Filter out empty dicts, converting them to None
        processed_metadatas = None
        if metadatas:
            processed_metadatas = [m if m else None for m in metadatas]
            # If all are None, pass None instead of list of Nones
            if all(m is None for m in processed_metadatas):
                processed_metadatas = None

        self.collection.add(
            ids=ids,
            documents=texts,
            embeddings=embeddings,
            metadatas=processed_metadatas,
        )

    def query(
        self,
        query_embedding: list[float],
        n_results: int = 5,
        where: dict | None = None,
    ) -> dict:
        """Query for similar documents."""
        return self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where,
        )

    def clear(self) -> None:
        """Remove all documents from the store."""
        self.client.delete_collection(self.collection.name)
        self.collection = self.client.get_or_create_collection(
            name=self.collection.name,
            metadata={"hnsw:space": "cosine"},
        )
