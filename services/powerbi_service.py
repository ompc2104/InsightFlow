"""Power BI-friendly export tables and ZIP package generation."""

from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np
import pandas as pd

from services.anomaly_service import AnomalyResult


@dataclass(frozen=True)
class PowerBIExportBundle:
    """Normalized tables ready to load into Power BI."""

    cleaned_data: pd.DataFrame
    kpi_summary: pd.DataFrame
    monthly_trend: pd.DataFrame
    category_analysis: pd.DataFrame
    anomaly_report: pd.DataFrame


def _date_column(dataframe: pd.DataFrame) -> str | None:
    for column in dataframe.columns:
        series = dataframe[column]
        if pd.api.types.is_datetime64_any_dtype(series):
            return str(column)
        if pd.api.types.is_object_dtype(series) or pd.api.types.is_string_dtype(series):
            non_null = series.dropna()
            if not non_null.empty and pd.to_datetime(non_null, errors="coerce", format="mixed").notna().mean() >= 0.8:
                return str(column)
    return None


def _kpi_summary(dataframe: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, object]] = [
        {"Metric": "row_count", "Column": "", "Value": len(dataframe)},
        {"Metric": "column_count", "Column": "", "Value": len(dataframe.columns)},
        {"Metric": "missing_value_count", "Column": "", "Value": int(dataframe.isna().sum().sum())},
        {"Metric": "duplicate_row_count", "Column": "", "Value": int(dataframe.duplicated().sum())},
    ]
    for column in dataframe.select_dtypes(include=np.number).columns:
        rows.extend(
            [
                {"Metric": "mean", "Column": str(column), "Value": dataframe[column].mean()},
                {"Metric": "median", "Column": str(column), "Value": dataframe[column].median()},
                {"Metric": "minimum", "Column": str(column), "Value": dataframe[column].min()},
                {"Metric": "maximum", "Column": str(column), "Value": dataframe[column].max()},
            ]
        )
    return pd.DataFrame(rows).round(4)


def _monthly_trend(dataframe: pd.DataFrame) -> pd.DataFrame:
    date_column = _date_column(dataframe)
    numeric_columns = list(dataframe.select_dtypes(include=np.number).columns)
    if not date_column or not numeric_columns:
        return pd.DataFrame(columns=["Month", "Metric", "Value"])
    working = dataframe[[date_column, *numeric_columns]].copy(deep=True)
    working[date_column] = pd.to_datetime(working[date_column], errors="coerce", format="mixed")
    working = working.dropna(subset=[date_column])
    if working.empty:
        return pd.DataFrame(columns=["Month", "Metric", "Value"])
    working["Month"] = working[date_column].dt.to_period("M").astype(str)
    grouped = working.groupby("Month", as_index=False)[numeric_columns].sum()
    return grouped.melt(id_vars="Month", var_name="Metric", value_name="Value").sort_values(["Month", "Metric"])


def _category_analysis(dataframe: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    date_column = _date_column(dataframe)
    for column in dataframe.select_dtypes(include=["object", "category", "bool"]).columns:
        if str(column) == date_column:
            continue
        counts = dataframe[column].value_counts(dropna=False).head(100)
        for value, count in counts.items():
            rows.append(
                {
                    "Column": str(column),
                    "Category": "(missing)" if pd.isna(value) else str(value),
                    "Count": int(count),
                    "Share %": round(float(count / len(dataframe) * 100), 4),
                }
            )
    return pd.DataFrame(rows, columns=["Column", "Category", "Count", "Share %"])


def build_powerbi_exports(
    dataframe: pd.DataFrame, anomaly_result: AnomalyResult | None = None
) -> PowerBIExportBundle:
    """Build stable export tables without mutating the source dataframe."""
    anomaly_report = (
        anomaly_result.scored_data.copy(deep=True)
        if anomaly_result is not None
        else pd.DataFrame()
    )
    return PowerBIExportBundle(
        cleaned_data=dataframe.copy(deep=True),
        kpi_summary=_kpi_summary(dataframe),
        monthly_trend=_monthly_trend(dataframe),
        category_analysis=_category_analysis(dataframe),
        anomaly_report=anomaly_report,
    )


def powerbi_package_bytes(bundle: PowerBIExportBundle) -> bytes:
    """Package Power BI tables as a ZIP archive of UTF-8 CSV files."""
    tables = {
        "cleaned_data.csv": bundle.cleaned_data,
        "kpi_summary.csv": bundle.kpi_summary,
        "monthly_trend.csv": bundle.monthly_trend,
        "category_analysis.csv": bundle.category_analysis,
    }
    if not bundle.anomaly_report.empty:
        tables["anomaly_report.csv"] = bundle.anomaly_report
    buffer = BytesIO()
    with ZipFile(buffer, mode="w", compression=ZIP_DEFLATED) as archive:
        for name, dataframe in tables.items():
            archive.writestr(name, dataframe.to_csv(index=False).encode("utf-8"))
    return buffer.getvalue()

