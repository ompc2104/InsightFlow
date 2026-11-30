"""Small, defensive client for a local Ollama server."""

from __future__ import annotations

from dataclasses import dataclass

import requests


class OllamaError(RuntimeError):
    """Raised when the local Ollama service cannot answer a request."""


@dataclass(frozen=True)
class OllamaService:
    """Client settings for Ollama's local HTTP API."""

    base_url: str
    model: str
    timeout_seconds: int = 120

    @property
    def _base_url(self) -> str:
        return self.base_url.rstrip("/")

    def is_available(self) -> bool:
        """Return whether Ollama responds to its local model-list endpoint."""
        try:
            response = requests.get(f"{self._base_url}/api/tags", timeout=5)
            return response.ok
        except requests.RequestException:
            return False

    def generate(self, prompt: str, system: str) -> str:
        """Generate text without streaming or executing any model output."""
        if not prompt.strip():
            raise OllamaError("The analysis prompt cannot be empty.")
        payload = {
            "model": self.model,
            "system": system,
            "prompt": prompt,
            "stream": False,
        }
        try:
            response = requests.post(
                f"{self._base_url}/api/generate",
                json=payload,
                timeout=self.timeout_seconds,
            )
            response.raise_for_status()
            body = response.json()
        except requests.Timeout as error:
            raise OllamaError("Ollama timed out while generating an answer.") from error
        except requests.ConnectionError as error:
            raise OllamaError(
                "Ollama is unavailable. Start Ollama and ensure the configured model is installed."
            ) from error
        except requests.RequestException as error:
            raise OllamaError(f"Ollama request failed: {error}") from error
        except ValueError as error:
            raise OllamaError("Ollama returned an invalid JSON response.") from error

        answer = body.get("response")
        if not isinstance(answer, str) or not answer.strip():
            raise OllamaError("Ollama returned no answer text.")
        return answer.strip()

