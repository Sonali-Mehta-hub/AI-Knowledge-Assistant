
from ingestion.pipeline import process_document
from embeddings.document_embedder import generate_document_embeddings
from vectorstore.chroma_store import get_collection, store_embeddings

files = [
    "../data/raw/synthetic/company_overview.md",
    "../data/raw/synthetic/employee_onboarding.docx",
    "../data/raw/synthetic/it_security_policy.pdf",
    "../data/raw/synthetic/employee_directory.csv",
]

all_records = []

for file_path in files:

    records = process_document(file_path)

    print(f"{file_path}: {len(records)} chunks")

    all_records.extend(records)

print("\nTotal chunks:", len(all_records))

embedded_records = generate_document_embeddings(all_records)

print("Total embeddings generated:", len(embedded_records))

collection = get_collection()

stored_count = store_embeddings(collection, embedded_records)

print("Records processed for storage:", stored_count)
print("Total records in ChromaDB:", collection.count())

stored_data = collection.get(
    limit=3,
    include=["documents", "metadatas", "embeddings"]
)

print("\nDATABASE VERIFICATION")

for index in range(len(stored_data["ids"])):
    print("\nID:", stored_data["ids"][index])
    print("DOCUMENT:", stored_data["documents"][index])
    print("METADATA:", stored_data["metadatas"][index])
    print("EMBEDDING DIMENSION:", len(stored_data["embeddings"][index]))
