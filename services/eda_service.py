"""Validated Plotly chart builders for exploratory data analysis."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


class EDAError(ValueError):
    """Raised when a chart request does not match the dataset schema."""


def _require_column(dataframe: pd.DataFrame, column: str | None, label: str) -> str:
    if not column or column not in dataframe.columns:
        raise EDAError(f"Select a valid {label} column.")
    return column


def _require_numeric(dataframe: pd.DataFrame, column: str, label: str) -> None:
    if not pd.api.types.is_numeric_dtype(dataframe[column]):
        raise EDAError(f"The {label} column must be numeric.")


def _date_like_copy(dataframe: pd.DataFrame, column: str) -> pd.DataFrame:
    result = dataframe.copy(deep=True)
    if not pd.api.types.is_datetime64_any_dtype(result[column]):
        result[column] = pd.to_datetime(result[column], errors="coerce", format="mixed")
    result = result.dropna(subset=[column])
    if result.empty:
        raise EDAError(f"Column '{column}' does not contain usable dates.")
    return result.sort_values(column)


def build_figure(
    dataframe: pd.DataFrame,
    chart_type: str,
    x: str | None = None,
    y: str | None = None,
    color: str | None = None,
) -> go.Figure:
    """Build one of the supported interactive charts without evaluating code."""
    supported = {"Histogram", "Bar chart", "Line chart", "Scatter plot", "Box plot", "Correlation heatmap"}
    if chart_type not in supported:
        raise EDAError(f"Chart type must be one of: {sorted(supported)}.")

    if chart_type == "Correlation heatmap":
        numeric = dataframe.select_dtypes(include=np.number)
        if len(numeric.columns) < 2:
            raise EDAError("At least two numeric columns are required for a correlation heatmap.")
        return px.imshow(
            numeric.corr().round(3),
            text_auto=True,
            color_continuous_scale="RdBu_r",
            zmin=-1,
            zmax=1,
            title="Numeric correlation matrix",
        )

    x_column = _require_column(dataframe, x, "x-axis")
    if color:
        _require_column(dataframe, color, "color")

    if chart_type == "Histogram":
        _require_numeric(dataframe, x_column, "x-axis")
        return px.histogram(dataframe, x=x_column, color=color, marginal="box", title=f"Distribution of {x_column}")

    if chart_type == "Bar chart":
        if y:
            _require_numeric(dataframe, y, "y-axis")
        return px.bar(dataframe, x=x_column, y=y, color=color, title=f"{y or 'Count'} by {x_column}")

    y_column = _require_column(dataframe, y, "y-axis")
    _require_numeric(dataframe, y_column, "y-axis")
    if chart_type == "Line chart":
        line_data = _date_like_copy(dataframe, x_column)
        return px.line(line_data, x=x_column, y=y_column, color=color, markers=True, title=f"{y_column} over {x_column}")
    if chart_type == "Scatter plot":
        _require_numeric(dataframe, x_column, "x-axis")
        return px.scatter(dataframe, x=x_column, y=y_column, color=color, trendline=None, title=f"{y_column} vs {x_column}")
    return px.box(dataframe, x=x_column, y=y_column, color=color, points="outliers", title=f"Distribution of {y_column}")

