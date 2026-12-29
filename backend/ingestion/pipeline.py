from ingestion.parser import parse_document
from ingestion.text_cleaner import clean_text
from ingestion.chunker import chunk_records


def process_document(file_path):
    records = parse_document(file_path)
    processed_records = []

    for record in records:
        processed_records.append(
            {
                "text": clean_text(record["text"]),
                "metadata": record["metadata"].copy(),
            }
        )

    return chunk_records(processed_records)
