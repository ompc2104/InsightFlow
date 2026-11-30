"""Tests for Power BI export tables and package generation."""

from io import BytesIO
from zipfile import ZipFile

import pandas as pd

from services.powerbi_service import build_powerbi_exports, powerbi_package_bytes


def test_powerbi_exports_create_tidy_tables() -> None:
    dataframe = pd.DataFrame(
        {
            "date": ["2025-01-01", "2025-01-15", "2025-02-01"],
            "amount": [10, 20, 5],
            "region": ["N", "N", "S"],
        }
    )
    bundle = build_powerbi_exports(dataframe)

    assert {"Metric", "Column", "Value"} == set(bundle.kpi_summary.columns)
    assert set(bundle.monthly_trend["Month"]) == {"2025-01", "2025-02"}
    assert set(bundle.category_analysis["Column"]) == {"region"}
    pd.testing.assert_frame_equal(bundle.cleaned_data, dataframe)


def test_powerbi_package_contains_expected_csv_files() -> None:
    dataframe = pd.DataFrame({"amount": [1, 2], "region": ["N", "S"]})
    bundle = build_powerbi_exports(dataframe)
    package = powerbi_package_bytes(bundle)

    with ZipFile(BytesIO(package)) as archive:
        assert set(archive.namelist()) == {
            "cleaned_data.csv",
            "kpi_summary.csv",
            "monthly_trend.csv",
            "category_analysis.csv",
        }

