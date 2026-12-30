from typing import Any

from pydantic import BaseModel, field_validator


class QueryRequest(BaseModel):
    query: str

    @field_validator("query")
    @classmethod
    def validate_query(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("Query cannot be empty.")
        if len(normalized) > 4000:
            raise ValueError("Query must be 4000 characters or fewer.")
        return normalized


class QueryResponse(BaseModel):
    answer: str
    citations: list[dict[str, Any]]
    sources: list[dict[str, Any]]
    provider: str | None
    is_mock: bool


class UploadResponse(BaseModel):
    status: str
    filename: str
    processed_chunks: int
