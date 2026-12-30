import hashlib
import logging
import re
import zipfile
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile
from starlette.concurrency import run_in_threadpool

from core.config import settings
from embeddings.document_embedder import generate_document_embeddings
from ingestion.pipeline import process_document
from vectorstore.chroma_store import get_collection, store_embeddings

logger = logging.getLogger(__name__)
UPLOAD_READ_SIZE = 64 * 1024


class UploadError(Exception):
    pass


class UnsupportedFileError(UploadError):
    pass


class EmptyUploadError(UploadError):
    pass


class FileTooLargeError(UploadError):
    pass


class InvalidDocumentError(UploadError):
    pass


class DocumentProcessingError(UploadError):
    pass


def _safe_filename(filename: str | None) -> str:
    basename = (filename or "").replace("\\", "/").rsplit("/", 1)[-1]
    safe_name = re.sub(r"[^A-Za-z0-9._-]+", "_", basename).strip("._")
    if not safe_name or safe_name in {".", ".."}:
        raise UnsupportedFileError("A valid filename is required.")
    return safe_name


def _validate_document_content(path: Path, extension: str) -> None:
    if extension == ".pdf":
        with path.open("rb") as document:
            if document.read(5) != b"%PDF-":
                raise InvalidDocumentError("The uploaded PDF file is invalid.")
        return

    if extension == ".docx":
        try:
            with zipfile.ZipFile(path) as document:
                if (
                    "word/document.xml" not in document.namelist()
                    or document.testzip() is not None
                ):
                    raise InvalidDocumentError(
                        "The uploaded DOCX file is invalid."
                    )
        except zipfile.BadZipFile as error:
            raise InvalidDocumentError(
                "The uploaded DOCX file is invalid."
            ) from error
        return

    try:
        content = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError as error:
        raise InvalidDocumentError(
            "The uploaded text document must use UTF-8 encoding."
        ) from error
    if not content.strip():
        raise EmptyUploadError("The uploaded file contains no text.")


def _process_staged_document(
    path: Path,
    filename: str,
    document_id: str,
) -> int:
    try:
        records = process_document(path)
        if not records:
            raise ValueError("The document did not produce any chunks.")
        for record in records:
            record["metadata"]["source"] = filename
            record["metadata"]["document_id"] = document_id
        embedded_records = generate_document_embeddings(records)
        stored_count = store_embeddings(
            get_collection(),
            embedded_records,
            document_id=document_id,
        )
        return stored_count
    except Exception as error:
        logger.exception("Document ingestion failed for %s.", filename)
        raise DocumentProcessingError(
            "Document processing failed."
        ) from error


async def upload_document(file: UploadFile) -> dict[str, str | int]:
    filename = _safe_filename(file.filename)
    extension = Path(filename).suffix.lower()
    if extension not in settings.allowed_extensions:
        raise UnsupportedFileError("This file extension is not supported.")

    staged_path = settings.upload_temp_dir / f"{uuid4().hex}{extension}"
    digest = hashlib.sha256()
    total_size = 0
    try:
        settings.upload_temp_dir.mkdir(parents=True, exist_ok=True)
        with staged_path.open("wb") as staged_file:
            while True:
                block = await file.read(UPLOAD_READ_SIZE)
                if not block:
                    break
                total_size += len(block)
                if total_size > settings.upload_max_bytes:
                    raise FileTooLargeError("The uploaded file exceeds the size limit.")
                digest.update(block)
                staged_file.write(block)

        if total_size == 0:
            raise EmptyUploadError("The uploaded file is empty.")

        _validate_document_content(staged_path, extension)
        document_id = hashlib.sha256(
            filename.casefold().encode("utf-8") + b"\0" + digest.digest()
        ).hexdigest()
        chunk_count = await run_in_threadpool(
            _process_staged_document,
            staged_path,
            filename,
            document_id,
        )
        return {
            "status": "processed",
            "filename": filename,
            "processed_chunks": chunk_count,
        }
    except UploadError:
        raise
    except OSError as error:
        logger.exception("Could not stage uploaded document %s.", filename)
        raise DocumentProcessingError(
            "Document processing failed."
        ) from error
    finally:
        staged_path.unlink(missing_ok=True)
        await file.close()
