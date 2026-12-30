import os
import tempfile
from dataclasses import dataclass
from math import isfinite
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

SUPPORTED_FILE_EXTENSIONS = frozenset({".pdf", ".docx", ".md", ".csv"})


def _positive_int(name: str, default: int) -> int:
    value = int(os.getenv(name, str(default)))
    if value <= 0:
        raise ValueError(f"{name} must be greater than zero.")
    return value


def _positive_float(name: str, default: float) -> float:
    value = float(os.getenv(name, str(default)))
    if not isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be a finite number greater than zero.")
    return value


def _unit_interval_float(name: str, default: float) -> float:
    value = float(os.getenv(name, str(default)))
    if not isfinite(value) or not 0.0 <= value <= 1.0:
        raise ValueError(f"{name} must be between 0.0 and 1.0.")
    return value


@dataclass
class Settings:
    app_env: str
    frontend_origin: str
    upload_max_bytes: int
    allowed_extensions: frozenset[str]
    upload_temp_dir: Path
    llm_provider: str
    ollama_base_url: str
    ollama_model: str
    ollama_timeout_seconds: float
    rag_min_similarity: float
    ollama_cloud_base_url: str
    ollama_cloud_model: str
    ollama_cloud_api_key: str

    @classmethod
    def from_env(cls) -> "Settings":
        extensions = os.getenv(
            "ALLOWED_FILE_EXTENSIONS", ".pdf,.docx,.md,.csv"
        )
        allowed_extensions = frozenset(
            extension.strip().lower()
            if extension.strip().startswith(".")
            else f".{extension.strip().lower()}"
            for extension in extensions.split(",")
            if extension.strip()
        )
        unsupported_extensions = allowed_extensions - SUPPORTED_FILE_EXTENSIONS
        if unsupported_extensions:
            raise ValueError(
                "ALLOWED_FILE_EXTENSIONS contains unsupported formats: "
                + ", ".join(sorted(unsupported_extensions))
            )
        return cls(
            app_env=os.getenv("APP_ENV", "development").strip().lower(),
            frontend_origin=os.getenv(
                "FRONTEND_ORIGIN", "http://localhost:3000"
            ).strip(),
            upload_max_bytes=_positive_int(
                "UPLOAD_MAX_BYTES", 10 * 1024 * 1024
            ),
            allowed_extensions=allowed_extensions,
            upload_temp_dir=Path(
                os.getenv("UPLOAD_TEMP_DIR", "").strip()
                or Path(tempfile.gettempdir()) / "ai-knowledge-assistant"
            ),
            llm_provider=os.getenv("LLM_PROVIDER", "ollama").strip().lower(),
            ollama_base_url=os.getenv(
                "OLLAMA_BASE_URL", "http://localhost:11434"
            ).strip(),
            ollama_model=os.getenv("OLLAMA_MODEL", "llama3.2:3b").strip(),
            ollama_timeout_seconds=_positive_float(
                "OLLAMA_TIMEOUT_SECONDS", 120.0
            ),
            rag_min_similarity=_unit_interval_float(
                "RAG_MIN_SIMILARITY", 0.60
            ),
            ollama_cloud_base_url=os.getenv(
                "OLLAMA_CLOUD_BASE_URL", ""
            ).strip(),
            ollama_cloud_model=os.getenv("OLLAMA_CLOUD_MODEL", "").strip(),
            ollama_cloud_api_key=os.getenv("OLLAMA_CLOUD_API_KEY", ""),
        )


settings = Settings.from_env()
