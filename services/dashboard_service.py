"""Deterministic dashboard summaries derived from loaded application data."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

import numpy as np
import pandas as pd

from services.insights_service import generate_business_insights


@dataclass(frozen=True)
class DashboardSnapshot:
    """Facts used by the home dashboard for the active dataset and session."""

    dataset_count: int
    active_dataset_name: str | None
    records: int
    columns: int
    missing_values: int
    duplicate_rows: int
    numerical_columns: int
    categorical_columns: int
    insights_generated: int
    findings: tuple[str, ...]
    dataset_summary: pd.DataFrame


def _empty_summary() -> pd.DataFrame:
    return pd.DataFrame(
        columns=[
            "Dataset",
            "Rows",
            "Columns",
            "Missing values",
            "Duplicate rows",
            "Numerical columns",
            "Categorical columns",
        ]
    )


def build_dashboard_snapshot(
    datasets: Mapping[str, Any], active_dataset_key: str | None = None
) -> DashboardSnapshot:
    """Build dashboard facts without mutating any loaded dataframe."""
    summary_rows: list[dict[str, object]] = []
    loaded_by_key: dict[str, Any] = {}
    for key, loaded in datasets.items():
        dataframe = loaded.dataframe
        loaded_by_key[key] = loaded
        summary_rows.append(
            {
                "Dataset": loaded.file_name,
                "Rows": len(dataframe),
                "Columns": len(dataframe.columns),
                "Missing values": int(dataframe.isna().sum().sum()),
                "Duplicate rows": int(dataframe.duplicated().sum()),
                "Numerical columns": len(dataframe.select_dtypes(include=np.number).columns),
                "Categorical columns": len(
                    dataframe.select_dtypes(include=["object", "category", "bool"]).columns
                ),
            }
        )

    selected_key = active_dataset_key if active_dataset_key in loaded_by_key else next(
        iter(loaded_by_key), None
    )
    selected = loaded_by_key.get(selected_key) if selected_key else None
    if selected is None:
        return DashboardSnapshot(
            dataset_count=len(datasets),
            active_dataset_name=None,
            records=0,
            columns=0,
            missing_values=0,
            duplicate_rows=0,
            numerical_columns=0,
            categorical_columns=0,
            insights_generated=0,
            findings=(),
            dataset_summary=_empty_summary(),
        )

    dataframe = selected.dataframe
    insights = generate_business_insights(dataframe) if not dataframe.empty else None
    findings = tuple(insights.findings) if insights is not None else ()
    return DashboardSnapshot(
        dataset_count=len(datasets),
        active_dataset_name=selected.file_name,
        records=len(dataframe),
        columns=len(dataframe.columns),
        missing_values=int(dataframe.isna().sum().sum()),
        duplicate_rows=int(dataframe.duplicated().sum()),
        numerical_columns=len(dataframe.select_dtypes(include=np.number).columns),
        categorical_columns=len(
            dataframe.select_dtypes(include=["object", "category", "bool"]).columns
        ),
        insights_generated=len(findings),
        findings=findings,
        dataset_summary=pd.DataFrame(summary_rows),
    )
