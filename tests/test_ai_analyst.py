"""Tests for bounded AI analyst context and Ollama integration."""

from unittest.mock import Mock, patch

import pandas as pd
import pytest
import requests

from services.ai_analyst_service import (
    ANALYST_SYSTEM_PROMPT,
    ask_analyst,
    build_analysis_prompt,
    build_dataset_context,
)
from services.ollama_service import OllamaError, OllamaService


def test_context_contains_calculated_facts_and_is_bounded() -> None:
    dataframe = pd.DataFrame({"sales": [10, 20], "region": ["North", "South"]})
    context = build_dataset_context(dataframe)
    assert '"row_count": 2' in context
    assert '"sales"' in context
    assert "North" in context


def test_prompt_rejects_empty_or_oversized_questions() -> None:
    with pytest.raises(ValueError, match="Ask a question"):
        build_analysis_prompt(" ", "{}")
    with pytest.raises(ValueError, match="2,000"):
        build_analysis_prompt("x" * 2_001, "{}")


def test_analyst_passes_context_to_client() -> None:
    dataframe = pd.DataFrame({"sales": [10, 20]})
    client = Mock()
    client.generate.return_value = "Sales total 30."
    response = ask_analyst(dataframe, "What are the sales?", client)

    assert response.answer == "Sales total 30."
    assert "row_count" in response.context
    client.generate.assert_called_once()
    assert client.generate.call_args.args[1] == ANALYST_SYSTEM_PROMPT


def test_ollama_client_uses_non_streaming_generate_request() -> None:
    response = Mock()
    response.raise_for_status.return_value = None
    response.json.return_value = {"response": "Answer"}
    with patch("services.ollama_service.requests.post", return_value=response) as post:
        answer = OllamaService("http://localhost:11434", "llama3.2").generate("prompt", "system")

    assert answer == "Answer"
    payload = post.call_args.kwargs["json"]
    assert payload["stream"] is False
    assert payload["model"] == "llama3.2"


def test_ollama_client_reports_connection_failure() -> None:
    with patch(
        "services.ollama_service.requests.post",
        side_effect=requests.ConnectionError("offline"),
    ):
        with pytest.raises(OllamaError, match="unavailable"):
            OllamaService("http://localhost:11434", "llama3.2").generate("prompt", "system")

