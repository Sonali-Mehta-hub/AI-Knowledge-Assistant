from pathlib import Path
from typing import Any
from uuid import uuid4

import chromadb
import numpy as np
import pytest

from rag import retriever
from rag.query_processor import process_query


SYNTHETIC_DOCUMENT = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "raw"
    / "synthetic"
    / "company_overview.md"
)


def _axis_vector(axis: int) -> list[float]:
    vector = [0.0] * 384
    vector[axis] = 1.0
    return vector


@pytest.fixture
def collection(monkeypatch: pytest.MonkeyPatch) -> Any:
    client = chromadb.EphemeralClient()
    test_collection = client.create_collection(
        name=f"retrieval_test_{uuid4().hex}",
        metadata={"hnsw:space": "cosine"},
    )
    monkeypatch.setattr(retriever, "get_collection", lambda: test_collection)
    return test_collection


@pytest.fixture
def synthetic_documents(collection: Any) -> Any:
    overview = SYNTHETIC_DOCUMENT.read_text(encoding="utf-8")
    collection.add(
        ids=["company_overview_0", "company_overview_1"],
        documents=[
            overview,
            "The Human Resources department manages employee onboarding.",
        ],
        embeddings=[_axis_vector(0), _axis_vector(1)],
        metadatas=[
            {
                "source": "company_overview.md",
                "file_type": "md",
                "section": "About the Company",
                "page": 1,
                "chunk_index": 0,
            },
            {
                "source": "company_overview.md",
                "file_type": "md",
                "section": "General Employee FAQs",
                "page": 2,
                "chunk_index": 1,
            },
        ],
    )
    return collection


def _set_query_embedding(
    monkeypatch: pytest.MonkeyPatch, axis: int
) -> None:
    monkeypatch.setattr(
        retriever,
        "generate_query_embedding",
        lambda _query: np.asarray(_axis_vector(axis), dtype=np.float32),
    )


def test_query_processor_trims_only_surrounding_whitespace() -> None:
    assert process_query("  What is Nexora's mission?  ") == (
        "What is Nexora's mission?"
    )


@pytest.mark.parametrize("query", ["", " \t"])
def test_query_processor_rejects_empty_queries(query: str) -> None:
    with pytest.raises(ValueError, match="cannot be empty"):
        process_query(query)


@pytest.mark.parametrize("query", [None, 42])
def test_query_processor_rejects_non_string_queries(query: object) -> None:
    with pytest.raises(TypeError, match="must be a string"):
        process_query(query)


def test_retrieve_semantic_matches_and_preserves_metadata(
    monkeypatch: pytest.MonkeyPatch, synthetic_documents: Any
) -> None:
    _set_query_embedding(monkeypatch, 0)

    results = retriever.retrieve("What does Nexora do?")

    assert results[0]["id"] == "company_overview_0"
    assert "Nexora Technologies" in results[0]["document"]
    assert results[0]["metadata"] == {
        "source": "company_overview.md",
        "file_type": "md",
        "section": "About the Company",
        "page": 1,
        "chunk_index": 0,
    }
    assert results[0]["distance"] == pytest.approx(0.0)
    assert results[0]["similarity"] == pytest.approx(1.0)


def test_retrieve_respects_top_k(
    monkeypatch: pytest.MonkeyPatch, synthetic_documents: Any
) -> None:
    _set_query_embedding(monkeypatch, 0)

    one_result = retriever.retrieve("company overview", top_k=1)
    two_results = retriever.retrieve("company overview", top_k=2)

    assert len(one_result) == 1
    assert len(two_results) == 2
    assert two_results[0]["id"] == "company_overview_0"


def test_retrieve_returns_cosine_distance_and_derived_similarity(
    monkeypatch: pytest.MonkeyPatch, synthetic_documents: Any
) -> None:
    _set_query_embedding(monkeypatch, 0)

    results = retriever.retrieve("company overview", top_k=2)

    assert results[0]["distance"] == pytest.approx(0.0)
    assert results[0]["similarity"] == pytest.approx(1.0)
    assert results[1]["distance"] == pytest.approx(1.0)
    assert results[1]["similarity"] == pytest.approx(0.0)


def test_retrieve_returns_no_results_when_distance_cutoff_excludes_matches(
    monkeypatch: pytest.MonkeyPatch, synthetic_documents: Any
) -> None:
    _set_query_embedding(monkeypatch, 2)

    results = retriever.retrieve(
        "a topic unrelated to the company overview",
        max_distance=0.1,
    )

    assert results == []


def test_retrieve_empty_collection_does_not_encode_query(
    monkeypatch: pytest.MonkeyPatch, collection: Any
) -> None:
    monkeypatch.setattr(
        retriever,
        "generate_query_embedding",
        lambda _query: pytest.fail("Embedding should not be generated"),
    )

    assert retriever.retrieve("valid query") == []


@pytest.mark.parametrize("query", ["", "  "])
def test_retrieve_rejects_empty_query(query: str, collection: Any) -> None:
    with pytest.raises(ValueError, match="cannot be empty"):
        retriever.retrieve(query)


@pytest.mark.parametrize("query", [None, 1, object()])
def test_retrieve_rejects_invalid_query_type(
    query: object, collection: Any
) -> None:
    with pytest.raises(TypeError, match="must be a string"):
        retriever.retrieve(query)


@pytest.mark.parametrize("top_k", [0, -1])
def test_retrieve_rejects_non_positive_top_k(top_k: int) -> None:
    with pytest.raises(ValueError, match="greater than zero"):
        retriever.retrieve("valid query", top_k=top_k)


def test_retrieve_rejects_boolean_top_k() -> None:
    with pytest.raises(TypeError, match="top_k must be an integer"):
        retriever.retrieve("valid query", top_k=True)


def test_retrieve_validates_cosine_distance_cutoff() -> None:
    with pytest.raises(ValueError, match="between 0.0 and 2.0"):
        retriever.retrieve("valid query", max_distance=2.1)
