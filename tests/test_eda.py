"""Tests for validated exploratory chart generation."""

import pandas as pd
import pytest

from services.eda_service import EDAError, build_figure


@pytest.fixture
def dataframe() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": ["2025-01-01", "2025-01-02", "2025-01-03"],
            "category": ["A", "B", "A"],
            "sales": [10, 20, 15],
            "cost": [5, 12, 8],
        }
    )


@pytest.mark.parametrize(
    ("chart_type", "x", "y"),
    [
        ("Histogram", "sales", None),
        ("Bar chart", "category", "sales"),
        ("Line chart", "date", "sales"),
        ("Scatter plot", "sales", "cost"),
        ("Box plot", "category", "sales"),
        ("Correlation heatmap", None, None),
    ],
)
def test_build_supported_charts(dataframe: pd.DataFrame, chart_type: str, x: str | None, y: str | None) -> None:
    figure = build_figure(dataframe, chart_type, x, y)
    assert figure.data


def test_chart_validation_rejects_non_numeric_histogram(dataframe: pd.DataFrame) -> None:
    with pytest.raises(EDAError, match="must be numeric"):
        build_figure(dataframe, "Histogram", "category")


def test_chart_validation_rejects_missing_date_values() -> None:
    dataframe = pd.DataFrame({"date": ["not-a-date"], "sales": [10]})
    with pytest.raises(EDAError, match="usable dates"):
        build_figure(dataframe, "Line chart", "date", "sales")

