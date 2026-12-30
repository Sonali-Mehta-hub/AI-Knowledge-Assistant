from typing import Any

import numpy as np

from embeddings.model import load_model

MODEL_DIMENSION = 384
QUERY_INSTRUCTION = "Represent this sentence for searching relevant passages: "


def generate_query_embedding(query: object) -> np.ndarray:
    if not isinstance(query, str):
        raise TypeError("Query must be a string.")

    normalized_query = query.strip()
    if not normalized_query:
        raise ValueError("Query cannot be empty.")

    model: Any = load_model()
    embedding = model.encode(
        QUERY_INSTRUCTION + normalized_query,
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=False,
    )
    vector = np.asarray(embedding, dtype=np.float32)

    if vector.shape != (MODEL_DIMENSION,):
        raise ValueError(
            f"Query embedding must have shape ({MODEL_DIMENSION},); "
            f"received {vector.shape}."
        )
    if not np.isfinite(vector).all():
        raise ValueError("Query embedding must contain only finite values.")

    norm = float(np.linalg.norm(vector))
    if norm == 0.0:
        raise ValueError("Query embedding cannot be a zero vector.")

    return vector / norm
