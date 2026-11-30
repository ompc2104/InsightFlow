"""Deterministic dataset profiling calculations.

This service only calculates facts from a dataframe. It does not call an LLM or
mutate the uploaded data, which keeps profiling reproducible and testable.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class DatasetProfile:
    """Calculated quality, schema, and descriptive statistics for a dataset."""

    row_count: int
    column_count: int
    missing_total: int
    duplicate_count: int
    column_summary: pd.DataFrame
    numeric_statistics: pd.DataFrame
    categorical_distributions: dict[str, pd.DataFrame]
    correlations: pd.DataFrame
    date_columns: list[str]


def _detect_date_columns(dataframe: pd.DataFrame) -> list[str]:
    """Identify datetime-like columns without changing the source dataframe."""
    date_columns: list[str] = []
    for column in dataframe.columns:
        series = dataframe[column]
        if pd.api.types.is_datetime64_any_dtype(series):
            date_columns.append(str(column))
            continue
        if not (
            pd.api.types.is_object_dtype(series)
            or pd.api.types.is_string_dtype(series)
        ):
            continue
        non_null = series.dropna()
        if non_null.empty:
            continue
        parsed = pd.to_datetime(non_null, errors="coerce", format="mixed")
        if parsed.notna().mean() >= 0.8:
            date_columns.append(str(column))
    return date_columns


def _column_summary(dataframe: pd.DataFrame) -> pd.DataFrame:
    summary = pd.DataFrame(
        {
            "Column": dataframe.columns.astype(str),
            "Data type": [str(dtype) for dtype in dataframe.dtypes],
            "Non-null values": dataframe.notna().sum().to_numpy(),
            "Missing values": dataframe.isna().sum().to_numpy(),
            "Missing %": (dataframe.isna().mean().mul(100).round(2)).to_numpy(),
            "Unique values": dataframe.nunique(dropna=True).to_numpy(),
        }
    )
    return summary


def _numeric_statistics(dataframe: pd.DataFrame) -> pd.DataFrame:
    numeric = dataframe.select_dtypes(include=np.number)
    if numeric.empty:
        return pd.DataFrame()
    statistics = numeric.describe().T.reset_index(names="Column")
    return statistics.rename(
        columns={
            "count": "Count",
            "mean": "Mean",
            "std": "Std. deviation",
            "min": "Minimum",
            "25%": "25th percentile",
            "50%": "Median",
            "75%": "75th percentile",
            "max": "Maximum",
        }
    ).round(4)


def _categorical_distributions(
    dataframe: pd.DataFrame, top_n: int = 10
) -> dict[str, pd.DataFrame]:
    categorical = dataframe.select_dtypes(include=["object", "category", "bool"])
    distributions: dict[str, pd.DataFrame] = {}
    for column in categorical.columns:
        counts = dataframe[column].value_counts(dropna=False).head(top_n)
        distributions[str(column)] = pd.DataFrame(
            {
                "Value": ["(missing)" if pd.isna(value) else str(value) for value in counts.index],
                "Count": counts.to_numpy(),
                "Percentage": (counts.div(len(dataframe)).mul(100).round(2)).to_numpy(),
            }
        )
    return distributions


def profile_dataset(dataframe: pd.DataFrame) -> DatasetProfile:
    """Calculate a complete profile without modifying ``dataframe``."""
    numeric = dataframe.select_dtypes(include=np.number)
    correlations = numeric.corr().round(4) if len(numeric.columns) >= 2 else pd.DataFrame()
    return DatasetProfile(
        row_count=len(dataframe),
        column_count=len(dataframe.columns),
        missing_total=int(dataframe.isna().sum().sum()),
        duplicate_count=int(dataframe.duplicated().sum()),
        column_summary=_column_summary(dataframe),
        numeric_statistics=_numeric_statistics(dataframe),
        categorical_distributions=_categorical_distributions(dataframe),
        correlations=correlations,
        date_columns=_detect_date_columns(dataframe),
    )

