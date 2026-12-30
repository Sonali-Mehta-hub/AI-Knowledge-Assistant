from fastapi import APIRouter, File, HTTPException, UploadFile

from api.schemas import UploadResponse
from services.document_service import (
    DocumentProcessingError,
    EmptyUploadError,
    FileTooLargeError,
    InvalidDocumentError,
    UnsupportedFileError,
    upload_document,
)

router = APIRouter(prefix="/api", tags=["documents"])


@router.post("/upload", response_model=UploadResponse, status_code=201)
async def upload_document_route(
    file: UploadFile = File(...),
) -> UploadResponse:
    try:
        result = await upload_document(file)
    except UnsupportedFileError as error:
        raise HTTPException(status_code=415, detail=str(error)) from error
    except EmptyUploadError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except FileTooLargeError as error:
        raise HTTPException(status_code=413, detail=str(error)) from error
    except InvalidDocumentError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    except DocumentProcessingError as error:
        raise HTTPException(
            status_code=500,
            detail="Document processing failed.",
        ) from error
    return UploadResponse(**result)
