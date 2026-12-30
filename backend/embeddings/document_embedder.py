from embeddings.model import load_model


def validate_records(records, batch_size):

    if not isinstance(records, list):
        raise TypeError("Records must be a list.")

    if not isinstance(batch_size, int) or isinstance(batch_size, bool):
        raise TypeError("Batch size must be an integer.")

    if batch_size <= 0:
        raise ValueError("Batch size must be greater than zero.")

    for index, record in enumerate(records):

        if not isinstance(record, dict):
            raise TypeError(f"Record at index {index} must be a dictionary.")

        if "text" not in record:
            raise ValueError(f"Text missing in record at index {index}.")

        if not isinstance(record["text"], str):
            raise TypeError(f"Text at index {index} must be a string.")

        if not record["text"].strip():
            raise ValueError(f"Text at index {index} cannot be empty.")

        if not isinstance(record.get("metadata"), dict):
            raise ValueError(f"Metadata at index {index} must be a dictionary.")


def generate_document_embeddings(records, batch_size=32):

    validate_records(records, batch_size)

    if not records:
        return []

    model = load_model()

    texts = [record["text"] for record in records]

    embeddings = model.encode(
        texts,
        batch_size=batch_size,
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=True,
    )

    results = []

    for record, embedding in zip(records, embeddings):
        results.append(
            {
                "text": record["text"],
                "metadata": record["metadata"].copy(),
                "embedding": embedding,
            }
        )

    return results
