"""Deterministic business-facing findings from dataset facts."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class BusinessInsights:
    """Calculated findings and recommendations for an executive summary."""

    row_count: int
    column_count: int
    missing_total: int
    duplicate_count: int
    numeric_metrics: pd.DataFrame
    top_categories: pd.DataFrame
    findings: list[str]
    recommendations: list[str]


def generate_business_insights(dataframe: pd.DataFrame) -> BusinessInsights:
    """Generate cautious, dataset-agnostic findings without inventing facts."""
    missing_by_column = dataframe.isna().sum()
    missing_total = int(missing_by_column.sum())
    duplicate_count = int(dataframe.duplicated().sum())
    numeric = dataframe.select_dtypes(include=np.number)
    numeric_metrics = pd.DataFrame()
    if not numeric.empty:
        numeric_metrics = numeric.describe().T.reset_index(names="Column")
        numeric_metrics = numeric_metrics.rename(
            columns={"count": "Count", "mean": "Mean", "50%": "Median", "min": "Minimum", "max": "Maximum"}
        )[["Column", "Count", "Mean", "Median", "Minimum", "Maximum"]].round(4)

    category_rows: list[dict[str, object]] = []
    for column in dataframe.select_dtypes(include=["object", "category", "bool"]).columns:
        counts = dataframe[column].value_counts(dropna=False)
        if not counts.empty:
            value = counts.index[0]
            category_rows.append(
                {
                    "Column": str(column),
                    "Top value": "(missing)" if pd.isna(value) else str(value),
                    "Count": int(counts.iloc[0]),
                    "Share %": round(float(counts.iloc[0] / len(dataframe) * 100), 2),
                }
            )
    top_categories = pd.DataFrame(category_rows)

    findings = [f"The dataset contains {len(dataframe):,} records across {len(dataframe.columns):,} columns."]
    if missing_total:
        highest_missing = missing_by_column.sort_values(ascending=False).iloc[0]
        highest_column = str(missing_by_column.sort_values(ascending=False).index[0])
        findings.append(f"There are {missing_total:,} missing values; '{highest_column}' has the most ({int(highest_missing):,}).")
    else:
        findings.append("No missing values were found in the uploaded dataset.")
    if duplicate_count:
        findings.append(f"The dataset contains {duplicate_count:,} duplicate records.")
    else:
        findings.append("No duplicate records were found.")
    if not numeric_metrics.empty:
        findings.append(f"{len(numeric_metrics):,} numeric columns are available for quantitative analysis.")
    if not top_categories.empty:
        top = top_categories.iloc[0]
        findings.append(f"The most common observed category is '{top['Top value']}' in '{top['Column']}' ({top['Share %']}% of records).")

    recommendations: list[str] = []
    if missing_total:
        recommendations.append("Review missing-value patterns before using the dataset for decisions or modeling.")
    if duplicate_count:
        recommendations.append("Confirm whether duplicate records are valid repeats before removing them.")
    if not recommendations:
        recommendations.append("Proceed with exploratory analysis and validate findings against business context.")
    recommendations.append("Treat observed patterns as hypotheses until they are validated with domain knowledge.")

    return BusinessInsights(
        row_count=len(dataframe),
        column_count=len(dataframe.columns),
        missing_total=missing_total,
        duplicate_count=duplicate_count,
        numeric_metrics=numeric_metrics,
        top_categories=top_categories,
        findings=findings,
        recommendations=recommendations,
    )

