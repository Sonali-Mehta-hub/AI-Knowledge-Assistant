import math
from typing import Any, TypedDict

from embeddings.query_embedder import generate_query_embedding
from rag.query_processor import process_query
from vectorstore.chroma_store import get_collection


class RetrievedChunk(TypedDict):
    id: str
    document: str
    metadata: dict[str, Any]
    distance: float
    similarity: float


def _validate_retrieval_options(top_k: object, max_distance: object) -> None:
    if not isinstance(top_k, int) or isinstance(top_k, bool):
        raise TypeError("top_k must be an integer.")
    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")

    if max_distance is not None:
        if (
            not isinstance(max_distance, (int, float))
            or isinstance(max_distance, bool)
        ):
            raise TypeError("max_distance must be a number or None.")
        if not math.isfinite(max_distance) or not 0.0 <= max_distance <= 2.0:
            raise ValueError("max_distance must be between 0.0 and 2.0.")


def _first_query_result(
    response: dict[str, Any], field: str, *, required: bool
) -> list[Any]:
    values = response.get(field)
    if values is None:
        if required:
            raise ValueError(f"ChromaDB response is missing {field}.")
        return []
    if not isinstance(values, list):
        raise ValueError(f"ChromaDB response field {field} has an invalid shape.")
    if not values:
        return []
    if not isinstance(values[0], list):
        raise ValueError(f"ChromaDB response field {field} has an invalid shape.")
    return values[0]


def _deduplicate_results(
    results: list[RetrievedChunk],
) -> list[RetrievedChunk]:
    unique_results: list[RetrievedChunk] = []
    positions: dict[tuple[str, Any, str], int] = {}

    for result in results:
        metadata = result["metadata"]
        source = metadata.get("source")
        chunk_index = metadata.get("chunk_index")
        document = result["document"]

        if (
            not isinstance(source, str)
            or chunk_index is None
            or not isinstance(document, str)
        ):
            unique_results.append(result)
            continue

        key = (source, chunk_index, document)
        position = positions.get(key)
        if position is None:
            positions[key] = len(unique_results)
            unique_results.append(result)
            continue

        legacy_id = f"{source}_{chunk_index}"
        if result["id"] == legacy_id:
            unique_results[position] = result

    return sorted(unique_results, key=lambda result: result["distance"])


def retrieve(
    query: object,
    top_k: int = 5,
    max_distance: float | None = None,
) -> list[RetrievedChunk]:
    _validate_retrieval_options(top_k, max_distance)
    processed_query = process_query(query)
    collection = get_collection()

    collection_count = collection.count()
    if collection_count == 0:
        return []

    query_embedding = generate_query_embedding(processed_query)
    result_count = min(top_k, collection_count)

    while True:
        response = collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=result_count,
            include=["documents", "metadatas", "distances"],
        )

        ids = _first_query_result(response, "ids", required=True)
        documents = _first_query_result(response, "documents", required=True)
        metadatas = _first_query_result(response, "metadatas", required=False)
        distances = _first_query_result(response, "distances", required=True)

        if not (len(ids) == len(documents) == len(distances)):
            raise ValueError("ChromaDB returned inconsistent result lengths.")
        if metadatas and len(metadatas) != len(ids):
            raise ValueError("ChromaDB returned inconsistent metadata lengths.")

        results: list[RetrievedChunk] = []
        for index, (record_id, document, raw_distance) in enumerate(
            zip(ids, documents, distances)
        ):
            distance = float(raw_distance)
            if not math.isfinite(distance):
                raise ValueError("ChromaDB returned a non-finite distance.")
            if max_distance is not None and distance > max_distance:
                continue

            metadata = metadatas[index] if metadatas else {}
            results.append(
                {
                    "id": record_id,
                    "document": document,
                    "metadata": dict(metadata) if metadata is not None else {},
                    "distance": distance,
                    "similarity": 1.0 - distance,
                }
            )

        unique_results = _deduplicate_results(results)
        if len(unique_results) >= top_k or result_count >= collection_count:
            return unique_results[:top_k]

        result_count = min(collection_count, max(result_count + 1, result_count * 2))
