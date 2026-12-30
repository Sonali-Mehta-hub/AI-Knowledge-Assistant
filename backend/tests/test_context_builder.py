from rag.context_builder import build_context
from rag.retriever import RetrievedChunk


def test_context_builder_preserves_chunk_metadata_and_citation() -> None:
    chunk: RetrievedChunk = {
        "id": "it_security_policy.pdf_7",
        "document": "Employees must enable multi-factor authentication.",
        "metadata": {
            "source": "it_security_policy.pdf",
            "file_type": "pdf",
            "section": "Account Security",
            "page": 3,
            "chunk_index": 7,
            "token_count": 12,
        },
        "distance": 0.12,
        "similarity": 0.88,
    }

    context = build_context([chunk])

    assert context == [
        {
            "id": "it_security_policy.pdf_7",
            "text": "Employees must enable multi-factor authentication.",
            "metadata": chunk["metadata"],
            "citation": {
                "source": "it_security_policy.pdf",
                "page": 3,
                "section": "Account Security",
                "chunk_index": 7,
            },
            "distance": 0.12,
            "similarity": 0.88,
        }
    ]


def test_context_builder_keeps_missing_citation_fields_missing() -> None:
    chunk: RetrievedChunk = {
        "id": "overview_0",
        "document": "Nexora Technologies provides digital solutions.",
        "metadata": {"source": "company_overview.md"},
        "distance": 0.0,
        "similarity": 1.0,
    }

    context = build_context([chunk])

    assert context[0]["citation"] == {"source": "company_overview.md"}
    assert context[0]["metadata"] == {"source": "company_overview.md"}


def test_context_builder_accepts_no_retrieved_chunks() -> None:
    assert build_context([]) == []
