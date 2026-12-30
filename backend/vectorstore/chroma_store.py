
import chromadb
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CHROMA_PATH = BASE_DIR / "storage" / "chroma"

COLLECTION_NAME = "nexora_knowledge_base"


def get_chroma_client():
    CHROMA_PATH.mkdir(parents=True, exist_ok=True)

    client = chromadb.PersistentClient(
        path=str(CHROMA_PATH)
    )

    return client


def get_collection():
    client = get_chroma_client()

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    return collection


def store_embeddings(collection, records, document_id=None):

    if not records:
        return 0

    ids = []
    documents = []
    embeddings = []
    metadatas = []

    for index, record in enumerate(records):

        if (
            not isinstance(record, dict)
            or "text" not in record
            or "metadata" not in record
        ):
            raise ValueError(f"Invalid record at index {index}")

        metadata = record["metadata"].copy()

        source = metadata.get("source", "unknown")
        chunk_index = metadata.get("chunk_index", index)

        record_id = (
            f"{document_id}_{chunk_index}"
            if document_id is not None
            else f"{source}_{chunk_index}"
        )

        metadata = {
            key: value
            for key, value in metadata.items()
            if value is not None
        }

        for key, value in metadata.items():
            if isinstance(value, list):
                metadata[key] = ", ".join(map(str, value))

        ids.append(record_id)
        documents.append(record["text"])
        embeddings.append(record["embedding"].tolist())
        metadatas.append(metadata)

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return len(ids)
