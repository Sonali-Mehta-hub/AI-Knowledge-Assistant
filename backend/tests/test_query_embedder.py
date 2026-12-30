import numpy as np
import pytest

from embeddings import query_embedder


class FakeModel:
    def __init__(self, embedding: np.ndarray) -> None:
        self.embedding = embedding
        self.encoded_text = None
        self.encode_options = None

    def encode(self, text: str, **kwargs: object) -> np.ndarray:
        self.encoded_text = text
        self.encode_options = kwargs
        return self.embedding


def test_query_embedding_uses_bge_instruction_and_is_normalized(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    model = FakeModel(np.arange(1, 385, dtype=np.float32))
    monkeypatch.setattr(query_embedder, "load_model", lambda: model)

    embedding = query_embedder.generate_query_embedding("  company mission?  ")

    assert model.encoded_text == (
        "Represent this sentence for searching relevant passages: "
        "company mission?"
    )
    assert model.encode_options == {
        "normalize_embeddings": True,
        "convert_to_numpy": True,
        "show_progress_bar": False,
    }
    assert embedding.shape == (384,)
    assert np.linalg.norm(embedding) == pytest.approx(1.0)


@pytest.mark.parametrize("query", ["", " \t\n"])
def test_query_embedding_rejects_empty_queries(
    monkeypatch: pytest.MonkeyPatch, query: str
) -> None:
    monkeypatch.setattr(
        query_embedder, "load_model", lambda: pytest.fail("Model should not load")
    )

    with pytest.raises(ValueError, match="cannot be empty"):
        query_embedder.generate_query_embedding(query)


@pytest.mark.parametrize("query", [None, 42, ["query"], True])
def test_query_embedding_rejects_non_string_queries(query: object) -> None:
    with pytest.raises(TypeError, match="must be a string"):
        query_embedder.generate_query_embedding(query)


def test_query_embedding_rejects_wrong_dimension(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        query_embedder,
        "load_model",
        lambda: FakeModel(np.ones(383, dtype=np.float32)),
    )

    with pytest.raises(ValueError, match="shape"):
        query_embedder.generate_query_embedding("company mission")


@pytest.mark.parametrize(
    "embedding",
    [
        np.zeros(384, dtype=np.float32),
        np.full(384, np.nan, dtype=np.float32),
    ],
)
def test_query_embedding_rejects_invalid_vectors(
    monkeypatch: pytest.MonkeyPatch, embedding: np.ndarray
) -> None:
    monkeypatch.setattr(
        query_embedder, "load_model", lambda: FakeModel(embedding)
    )

    with pytest.raises(ValueError):
        query_embedder.generate_query_embedding("company mission")
