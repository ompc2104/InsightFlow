"""Central configuration for InsightFlow.

Keeping operational limits and service defaults here makes later modules easier
to test and keeps UI code free from hard-coded environment details.
"""

from dataclasses import dataclass
import os


def _read_positive_int(name: str, default: int) -> int:
    """Read a positive integer environment setting without crashing startup."""
    try:
        value = int(os.getenv(name, str(default)))
    except (TypeError, ValueError):
        return default
    return value if value > 0 else default


@dataclass(frozen=True)
class Settings:
    """Runtime settings loaded from environment variables with safe defaults."""

    app_name: str = "InsightFlow"
    max_upload_size_mb: int = _read_positive_int("INSIGHTFLOW_MAX_UPLOAD_SIZE_MB", 100)
    max_rows: int = _read_positive_int("INSIGHTFLOW_MAX_ROWS", 1_000_000)
    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    ollama_model: str = os.getenv("OLLAMA_MODEL", "llama3.2")
    ollama_timeout_seconds: int = _read_positive_int("OLLAMA_TIMEOUT_SECONDS", 120)


settings = Settings()

