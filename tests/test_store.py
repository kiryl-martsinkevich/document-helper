"""Tests for ChromaDB vector store."""

from document_helper.embeddings.store import VectorStore


def test_store_and_query():
    """Store adds documents and query returns similar ones."""
    store = VectorStore()

    # Add documents with embeddings
    store.add(
        ids=["doc1", "doc2", "doc3"],
        texts=["Introduction to Python", "Methods for testing", "Results analysis"],
        embeddings=[
            [0.1, 0.2, 0.3],
            [0.4, 0.5, 0.6],
            [0.7, 0.8, 0.9],
        ],
        metadatas=[
            {"section": "intro"},
            {"section": "methods"},
            {"section": "results"},
        ],
    )

    # Query with embedding similar to first doc
    results = store.query(
        query_embedding=[0.1, 0.2, 0.31],
        n_results=1,
    )

    assert len(results["ids"][0]) == 1
    assert results["ids"][0][0] == "doc1"


def test_clear():
    """Clear removes all documents."""
    store = VectorStore()

    store.add(
        ids=["doc1"],
        texts=["Test"],
        embeddings=[[0.1, 0.2, 0.3]],
        metadatas=[{}],
    )

    store.clear()

    results = store.query(
        query_embedding=[0.1, 0.2, 0.3],
        n_results=1,
    )

    assert len(results["ids"][0]) == 0
