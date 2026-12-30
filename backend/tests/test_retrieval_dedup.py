import numpy as np

from rag import retriever


class FakeCollection:
    def __init__(self, records):
        self.records = records
        self.query_sizes = []

    def count(self):
        return len(self.records)

    def query(self, query_embeddings, n_results, include):
        self.query_sizes.append(n_results)
        selected = self.records[:n_results]
        return {
            "ids": [[record["id"] for record in selected]],
            "documents": [[record["document"] for record in selected]],
            "metadatas": [[record["metadata"] for record in selected]],
            "distances": [[record["distance"] for record in selected]],
        }


def _record(record_id, text, distance, source="employee_onboarding.docx",
            chunk_index=0):
    return {
        "id": record_id,
        "document": text,
        "metadata": {"source": source, "chunk_index": chunk_index},
        "distance": distance,
    }


def test_retrieve_collapses_exact_duplicate_and_prefers_legacy_id(monkeypatch):
    collection = FakeCollection(
        [
            _record(
                "content-hash_0",
                "Employees receive onboarding materials.",
                0.1,
            ),
            _record(
                "employee_onboarding.docx_0",
                "Employees receive onboarding materials.",
                0.1,
            ),
            _record(
                "employee_onboarding.docx_1",
                "New employees meet their manager.",
                0.2,
                chunk_index=1,
            ),
        ]
    )
    monkeypatch.setattr(retriever, "get_collection", lambda: collection)
    monkeypatch.setattr(
        retriever,
        "generate_query_embedding",
        lambda query: np.asarray([1.0], dtype=np.float32),
    )

    results = retriever.retrieve("onboarding", top_k=2)

    assert [result["id"] for result in results] == [
        "employee_onboarding.docx_0",
        "employee_onboarding.docx_1",
    ]
    assert collection.query_sizes == [2, 3]


def test_retrieve_keeps_same_chunk_index_when_text_differs(monkeypatch):
    collection = FakeCollection(
        [
            _record(
                "employee_onboarding.docx_0",
                "Original onboarding instructions.",
                0.1,
            ),
            _record(
                "content-hash_0",
                "Updated onboarding instructions.",
                0.2,
            ),
        ]
    )
    monkeypatch.setattr(retriever, "get_collection", lambda: collection)
    monkeypatch.setattr(
        retriever,
        "generate_query_embedding",
        lambda query: np.asarray([1.0], dtype=np.float32),
    )

    results = retriever.retrieve("onboarding", top_k=2)

    assert len(results) == 2
    assert {result["document"] for result in results} == {
        "Original onboarding instructions.",
        "Updated onboarding instructions.",
    }
