"""Central configuration for InsightFlow.

Keeping operational limits and service defaults here makes later modules easier
to test and keeps UI code free from hard-coded environment details.
"""

from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    """Runtime settings loaded from environment variables with safe defaults."""

    app_name: str = "InsightFlow"
    max_upload_size_mb: int = int(os.getenv("INSIGHTFLOW_MAX_UPLOAD_SIZE_MB", "100"))
    max_rows: int = int(os.getenv("INSIGHTFLOW_MAX_ROWS", "1000000"))
    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    ollama_model: str = os.getenv("OLLAMA_MODEL", "llama3.2")
    ollama_timeout_seconds: int = int(os.getenv("OLLAMA_TIMEOUT_SECONDS", "120"))


settings = Settings()

