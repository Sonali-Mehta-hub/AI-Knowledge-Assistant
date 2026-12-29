from pathlib import Path

from ingestion.markdown_parser import parse_markdown
from ingestion.docx_parser import parse_docx
from ingestion.pdf_parser import parse_pdf
from ingestion.csv_parser import parse_csv

SUPPORTED_FORMATS = {
    ".md": parse_markdown,
    ".docx": parse_docx,
    ".pdf": parse_pdf,
    ".csv": parse_csv,
}


def parse_document(file_path):
    file_path = Path(file_path)

    # Check supported file format first
    extension = file_path.suffix.lower()

    if extension not in SUPPORTED_FORMATS:
        raise ValueError(f"Unsupported file format: {extension}")

    # Check whether file exists
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    # Check whether the path is a file
    if not file_path.is_file():
        raise ValueError(f"Expected a file, got a directory: {file_path}")

    # Check whether file is empty
    if file_path.stat().st_size == 0:
        raise ValueError(f"File is empty: {file_path.name}")

    parser = SUPPORTED_FORMATS[extension]

    try:
        records = parser(file_path)

        if not records:
            raise ValueError(f"No content extracted from: {file_path.name}")

        return records

    except Exception as error:
        raise RuntimeError(f"Failed to parse {file_path.name}: {error}") from error
