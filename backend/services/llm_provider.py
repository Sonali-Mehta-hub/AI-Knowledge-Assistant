import json

from services.ollama_client import OllamaLLM


class LLMConfigurationError(RuntimeError):
    pass


class DevelopmentMockLLM:
    def generate(self, prompt: str) -> str:
        return json.dumps(
            {
                "answer": (
                    "Development-only mock response. No AI-generated answer "
                    "is available until an LLM provider is configured."
                ),
                "evidence_ids": [],
            }
        )


def get_llm_client(
    app_env: str,
    provider_name: str,
    *,
    ollama_base_url: str,
    ollama_model: str,
    ollama_timeout_seconds: float,
):
    if provider_name == "mock":
        if app_env not in {"development", "test"}:
            raise LLMConfigurationError(
                "The mock provider is only available in development and tests."
            )
        return DevelopmentMockLLM()

    if provider_name == "ollama":
        if not ollama_model:
            raise LLMConfigurationError("OLLAMA_MODEL must be configured.")
        return OllamaLLM(
            base_url=ollama_base_url,
            model=ollama_model,
            timeout_seconds=ollama_timeout_seconds,
        )

    if provider_name == "ollama_cloud":
        raise LLMConfigurationError(
            f"The configured provider '{provider_name}' is not integrated yet."
        )

    raise LLMConfigurationError("The configured LLM provider is unsupported.")
