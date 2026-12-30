from fastapi import APIRouter, HTTPException

from api.schemas import QueryRequest, QueryResponse
from services.query_service import QueryServiceError, answer_query

router = APIRouter(prefix="/api", tags=["query"])


@router.post("/query", response_model=QueryResponse)
def query_knowledge_base(request: QueryRequest) -> QueryResponse:
    try:
        result = answer_query(request.query)
    except QueryServiceError as error:
        raise HTTPException(
            status_code=503,
            detail="The knowledge assistant could not process the query.",
        ) from error
    return QueryResponse(**result)
