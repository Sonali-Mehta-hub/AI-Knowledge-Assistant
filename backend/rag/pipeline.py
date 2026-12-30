from core.config import settings
from rag.retriever import retrieve
from rag.context_builder import build_context
from rag.generator import generate_answer


def run_rag_pipeline(query: str, llm_client) -> dict:
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query cannot be empty.")

    max_distance = 1.0 - settings.rag_min_similarity
    retrieved_chunks = retrieve(
        query,
        top_k=5,
        max_distance=max_distance,
    )
    relevant_chunks = [
        chunk
        for chunk in retrieved_chunks
        if chunk["similarity"] >= settings.rag_min_similarity
    ]

    if not relevant_chunks:
        return {
            "answer": (
                "The available documentation does not provide an answer "
                "to this question."
            ),
            "citations": [],
            "sources": [],
            "_generation_used": False,
        }

    context = build_context(relevant_chunks)

    generated = generate_answer(query, context, llm_client)
    context_by_id = {chunk["id"]: chunk for chunk in context}
    evidence_context = []
    seen_evidence_ids = set()
    for evidence_id in generated.evidence_ids:
        if evidence_id in context_by_id and evidence_id not in seen_evidence_ids:
            evidence_context.append(context_by_id[evidence_id])
            seen_evidence_ids.add(evidence_id)

    citations = [chunk["citation"] for chunk in evidence_context]

    return {
        "answer": generated.answer,
        "citations": citations,
        "sources": evidence_context,
        "_generation_used": True,
    }
