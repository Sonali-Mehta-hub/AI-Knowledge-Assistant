import io
import zipfile

import pytest
from fastapi.testclient import TestClient

from core.config import settings
from main import app

client = TestClient(app)


def _docx_bytes() -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as document:
        document.writestr("word/document.xml", "<document/>")
    return buffer.getvalue()


def _mock_document_pipeline(monkeypatch):
    def process_document(path):
        return [{"text": "Document text", "metadata": {"source": path.name}}]

    def generate_document_embeddings(records):
        return records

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
        "services.document_service.store_embeddings",
        lambda collection, records, document_id=None: len(records),
    )


def test_root_and_health_endpoints():
    assert client.get("/").json()["message"] == "Welcome to AI Knowledge Assistant"
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_query_endpoint_returns_answer_and_mock_disclosure(monkeypatch):
    monkeypatch.setattr(settings, "app_env", "test")
    monkeypatch.setattr(settings, "llm_provider", "mock")
    monkeypatch.setattr(
        "services.query_service.run_rag_pipeline",
        lambda query, llm_client: {
            "answer": "Development-only mock response.",
            "citations": [{"source": "guide.md"}],
            "sources": [{"text": "context"}],
        },
    )

    response = client.post("/api/query", json={"query": " Where is the guide? "})

    assert response.status_code == 200
    assert response.json()["answer"] == "Development-only mock response."
    assert response.json()["citations"] == [{"source": "guide.md"}]
    assert response.json()["is_mock"] is True
    assert response.json()["provider"] == "mock"


@pytest.mark.parametrize("query", ["Hi", "Hiii", "Good morning"])
def test_query_endpoint_answers_greetings_without_llm_or_retrieval(
    monkeypatch, query
):
    monkeypatch.setattr(settings, "llm_provider", "ollama")
    monkeypatch.setattr(
        "services.query_service.get_llm_client",
        lambda *args, **kwargs: pytest.fail(
            "Greeting handling must not create an LLM client."
        ),
    )
    monkeypatch.setattr(
        "services.query_service.run_rag_pipeline",
        lambda *args, **kwargs: pytest.fail(
            "Greeting handling must not call retrieval."
        ),
    )

    response = client.post("/api/query", json={"query": query})

    assert response.status_code == 200
    assert response.json() == {
        "answer": "Hello! How can I help you today?",
        "citations": [],
        "sources": [],
        "provider": "ollama",
        "is_mock": False,
    }


def test_query_endpoint_does_not_treat_knowledge_question_as_greeting(
    monkeypatch,
):
    monkeypatch.setattr(settings, "llm_provider", "ollama")
    monkeypatch.setattr(
        "services.query_service.get_llm_client",
        lambda *args, **kwargs: object(),
    )
    observed = {}

    def run_pipeline(query, llm_client):
        observed["query"] = query
        return {
            "answer": "Employees must use unique passwords.",
            "citations": [{"source": "it_security_policy.pdf"}],
            "sources": [{"id": "password-1"}],
            "_generation_used": True,
        }

    monkeypatch.setattr(
        "services.query_service.run_rag_pipeline", run_pipeline
    )

    response = client.post(
        "/api/query",
        json={"query": "Hi, what is the password policy?"},
    )

    assert response.status_code == 200
    assert observed["query"] == "Hi, what is the password policy?"
    assert response.json()["provider"] == "ollama"
    assert response.json()["is_mock"] is False


@pytest.mark.parametrize("payload", [{"query": ""}, {"query": "   "}, {}])
def test_query_endpoint_rejects_empty_or_missing_query(payload):
    response = client.post("/api/query", json=payload)
    assert response.status_code == 422


def test_query_endpoint_no_context_does_not_claim_mock_generation(monkeypatch):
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

    response = client.post("/api/query", json={"query": "Unknown topic"})

    assert response.status_code == 200
    assert response.json()["citations"] == []
    assert response.json()["sources"] == []
    assert response.json()["provider"] is None
    assert response.json()["is_mock"] is False


def test_query_endpoint_reports_retrieval_failure_without_details(monkeypatch):
    monkeypatch.setattr(settings, "app_env", "test")
    monkeypatch.setattr(
        "services.query_service.run_rag_pipeline",
        lambda query, llm_client: (_ for _ in ()).throw(
            RuntimeError("internal retrieval detail")
        ),
    )

    response = client.post("/api/query", json={"query": "Search"})

    assert response.status_code == 503
    assert "internal retrieval detail" not in response.text


@pytest.mark.parametrize(
    ("filename", "content"),
    [
        ("notes.md", b"# Notes\nSome content."),
        ("table.csv", b"name,value\nsample,1\n"),
        ("report.pdf", b"%PDF-1.7\nsample"),
        ("manual.docx", _docx_bytes()),
    ],
)
def test_upload_accepts_supported_document_types(
    monkeypatch, tmp_path, filename, content
):
    monkeypatch.setattr(settings, "upload_temp_dir", tmp_path)
    _mock_document_pipeline(monkeypatch)

    response = client.post(
        "/api/upload",
        files={"file": (filename, content, "application/octet-stream")},
    )

    assert response.status_code == 201
    assert response.json() == {
        "status": "processed",
        "filename": filename,
        "processed_chunks": 1,
    }
    assert list(tmp_path.iterdir()) == []


def test_upload_rejects_unsupported_extension(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "upload_temp_dir", tmp_path)

    response = client.post(
        "/api/upload", files={"file": ("notes.txt", b"content")}
    )

    assert response.status_code == 415
    assert list(tmp_path.iterdir()) == []


def test_upload_rejects_empty_file(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "upload_temp_dir", tmp_path)

    response = client.post(
        "/api/upload", files={"file": ("notes.md", b"")}
    )

    assert response.status_code == 400
    assert list(tmp_path.iterdir()) == []


def test_upload_rejects_invalid_document_content(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "upload_temp_dir", tmp_path)

    response = client.post(
        "/api/upload", files={"file": ("report.pdf", b"not a PDF")}
    )

    assert response.status_code == 422
    assert list(tmp_path.iterdir()) == []


def test_upload_enforces_configured_file_size_limit(monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "upload_temp_dir", tmp_path)
    monkeypatch.setattr(settings, "upload_max_bytes", 4)

    response = client.post(
        "/api/upload", files={"file": ("notes.md", b"12345")}
    )

    assert response.status_code == 413
    assert list(tmp_path.iterdir()) == []


def test_upload_returns_safe_error_when_ingestion_fails(monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "upload_temp_dir", tmp_path)
    monkeypatch.setattr(
        "services.document_service.process_document",
        lambda path: (_ for _ in ()).throw(RuntimeError("internal detail")),
    )

    response = client.post(
        "/api/upload",
        files={"file": ("notes.md", b"# Notes\nSome content.")},
    )

    assert response.status_code == 500
    assert "internal detail" not in response.text
    assert list(tmp_path.iterdir()) == []
