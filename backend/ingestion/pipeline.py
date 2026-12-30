from ingestion.parser import parse_document
from ingestion.text_cleaner import clean_text
from ingestion.redaction import redact_sensitive_data
from ingestion.chunker import chunk_records


def process_document(file_path):
    records = parse_document(file_path)
    processed_records = []

    for record in records:

        cleaned_text = clean_text(record["text"])

        redacted_text = redact_sensitive_data(cleaned_text)

        processed_records.append(
            {
                "text": redacted_text,
                "metadata": record["metadata"].copy(),
            }
        )

    return chunk_records(processed_records)
