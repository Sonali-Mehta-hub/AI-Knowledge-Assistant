import asyncio
import io

from fastapi import UploadFile
import numpy as np

from core.config import settings
from services.document_service import upload_document
from services.query_service import answer_query
from vectorstore.chroma_store import store_embeddings


def test_query_service_marks_no_context_as_non_generated(monkeypatch):
    monkeypatch.setattr(settings, "app_env", "test")
    monkeypatch.setattr(settings, "llm_provider", "mock")
    monkeypatch.setattr(
        "services.query_service.run_rag_pipeline",
        lambda query, llm_client: {
            "answer": "No relevant information was found.",
            "citations": [],
            "sources": [],
        },
    )

    result = answer_query("unknown")

    assert result["provider"] is None
    assert result["is_mock"] is False


def test_document_service_attaches_stable_document_id_and_cleans_temp_file(
    monkeypatch, tmp_path
):
    monkeypatch.setattr(settings, "upload_temp_dir", tmp_path)
    captured = {}

    def process_document(path):
        return [{"text": "Text", "metadata": {"source": path.name}}]

    def generate_document_embeddings(records):
        captured["metadata"] = records[0]["metadata"].copy()
        return records

    def store_embeddings(collection, records, document_id=None):
        captured["document_id"] = document_id
        return len(records)

    monkeypatch.setattr(
        "services.document_service.process_document", process_document
    )
    monkeypatch.setattr(
        "services.document_service.generate_document_embeddings",
        generate_document_embeddings,
    )
    monkeypatch.setattr(
        "services.document_service.get_collection", lambda: object()
    )
    monkeypatch.setattr(
        "services.document_service.store_embeddings", store_embeddings
    )
    upload = UploadFile(
        filename="folder\\private notes.md",
        file=io.BytesIO(b"# Text"),
    )

    result = asyncio.run(upload_document(upload))

    assert result["filename"] == "private_notes.md"
    assert result["processed_chunks"] == 1
    assert captured["metadata"]["source"] == "private_notes.md"
    assert captured["metadata"]["document_id"] == captured["document_id"]
    assert len(captured["document_id"]) == 64
    assert list(tmp_path.iterdir()) == []


def test_storage_namespaces_upload_ids_and_preserves_legacy_default():
    class Collection:
        def upsert(self, **values):
            self.values = values

    record = {
        "text": "Text",
        "metadata": {"source": "notes.md", "chunk_index": 3},
        "embedding": np.array([0.1, 0.2]),
    }

    collection = Collection()
    store_embeddings(collection, [record], document_id="content-digest")
    assert collection.values["ids"] == ["content-digest_3"]

    store_embeddings(collection, [record])
    assert collection.values["ids"] == ["notes.md_3"]
