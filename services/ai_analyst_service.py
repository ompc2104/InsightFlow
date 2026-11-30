"""Deterministic context and prompt construction for the AI analyst."""

from __future__ import annotations

import json
from dataclasses import dataclass

import numpy as np
import pandas as pd

from services.ollama_service import OllamaService


ANALYST_SYSTEM_PROMPT = """You are InsightFlow's data analyst. Answer only from the supplied dataset context.
Never execute or suggest executing Python, SQL, shell commands, or arbitrary code.
Never invent numbers, columns, rows, or business facts. If the context is insufficient,
say so clearly. Distinguish calculated facts from cautious interpretation. Keep answers
concise and explain which provided metrics support the conclusion."""


@dataclass(frozen=True)
class AnalystResponse:
    """A model answer together with the deterministic context used to produce it."""

    question: str
    answer: str
    context: str


def build_dataset_context(dataframe: pd.DataFrame, max_sample_rows: int = 5) -> str:
    """Create a bounded, JSON context from dataframe facts only."""
    numeric = dataframe.select_dtypes(include=np.number)
    numeric_stats = numeric.describe().round(4).to_dict() if not numeric.empty else {}
    categorical: dict[str, dict[str, int]] = {}
    for column in dataframe.select_dtypes(include=["object", "category", "bool"]).columns:
        counts = dataframe[column].value_counts(dropna=False).head(5)
        categorical[str(column)] = {
            "(missing)" if pd.isna(value) else str(value): int(count)
            for value, count in counts.items()
        }
    context = {
        "row_count": int(len(dataframe)),
        "column_count": int(len(dataframe.columns)),
        "columns": [str(column) for column in dataframe.columns],
        "missing_values_by_column": {
            str(column): int(value) for column, value in dataframe.isna().sum().items() if value
        },
        "duplicate_row_count": int(dataframe.duplicated().sum()),
        "numeric_statistics": numeric_stats,
        "top_categorical_values": categorical,
        "sample_rows": dataframe.head(max_sample_rows).to_dict(orient="records"),
    }
    return json.dumps(context, default=str, ensure_ascii=False, indent=2)


def build_analysis_prompt(question: str, context: str) -> str:
    """Build a bounded prompt that separates the question from dataset facts."""
    question = question.strip()
    if not question:
        raise ValueError("Ask a question about the dataset.")
    if len(question) > 2_000:
        raise ValueError("Question must be 2,000 characters or fewer.")
    return (
        "Dataset context (calculated by InsightFlow):\n"
        f"{context}\n\n"
        "User question:\n"
        f"{question}\n\n"
        "Answer using only the dataset context above."
    )


def ask_analyst(
    dataframe: pd.DataFrame, question: str, ollama: OllamaService
) -> AnalystResponse:
    """Ask Ollama for an interpretation of deterministic dataframe context."""
    context = build_dataset_context(dataframe)
    prompt = build_analysis_prompt(question, context)
    answer = ollama.generate(prompt, ANALYST_SYSTEM_PROMPT)
    return AnalystResponse(question=question.strip(), answer=answer, context=context)

