import logging
from typing import Any

from core.config import settings
from rag.pipeline import run_rag_pipeline
from rag.query_processor import is_greeting, process_query
from services.llm_provider import get_llm_client

logger = logging.getLogger(__name__)


class QueryServiceError(RuntimeError):
    pass


def answer_query(query: str) -> dict[str, Any]:
    normalized_query = process_query(query)
    if is_greeting(normalized_query):
        return {
            "answer": "Hello! How can I help you today?",
            "citations": [],
            "sources": [],
            "provider": settings.llm_provider,
            "is_mock": False,
        }

    try:
        client = get_llm_client(
            settings.app_env,
            settings.llm_provider,
            ollama_base_url=settings.ollama_base_url,
            ollama_model=settings.ollama_model,
            ollama_timeout_seconds=settings.ollama_timeout_seconds,
        )
        result = run_rag_pipeline(normalized_query, client)
    except Exception as error:
        logger.exception("Knowledge query processing failed.")
        raise QueryServiceError("Query processing failed.") from error

    result = dict(result)
    generation_used = result.pop(
        "_generation_used", bool(result.get("sources"))
    )
    return {
        **result,
        "provider": settings.llm_provider if generation_used else None,
        "is_mock": settings.llm_provider == "mock" and generation_used,
    }
