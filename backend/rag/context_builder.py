from typing import Any, TypedDict

from rag.retriever import RetrievedChunk

CITATION_FIELDS = ("source", "page", "section", "chunk_index")


class Citation(TypedDict, total=False):
    source: Any
    page: Any
    section: Any
    chunk_index: Any


class ContextChunk(TypedDict):
    id: str
    text: str
    metadata: dict[str, Any]
    citation: Citation
    distance: float
    similarity: float


def build_context(chunks: list[RetrievedChunk]) -> list[ContextChunk]:
    context: list[ContextChunk] = []
    for chunk in chunks:
        metadata = dict(chunk["metadata"])
        citation: Citation = {
            key: metadata[key] for key in CITATION_FIELDS if key in metadata
        }
        context.append(
            {
                "id": chunk["id"],
                "text": chunk["document"],
                "metadata": metadata,
                "citation": citation,
                "distance": chunk["distance"],
                "similarity": chunk["similarity"],
            }
        )
    return context
