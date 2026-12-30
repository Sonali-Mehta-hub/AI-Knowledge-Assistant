from fastapi import APIRouter

router = APIRouter()


@router.get("/")
def home() -> dict[str, str]:
    return {"message": "Welcome to AI Knowledge Assistant"}


@router.get("/health")
def health_check() -> dict[str, str]:
    return {
        "status": "healthy",
        "message": "Backend is running successfully",
    }
