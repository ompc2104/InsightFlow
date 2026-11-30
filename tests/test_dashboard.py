"""Tests for dashboard facts and empty-session behavior."""

from types import SimpleNamespace

import pandas as pd

from services.dashboard_service import build_dashboard_snapshot


def test_dashboard_uses_active_dataset_facts() -> None:
    dataframe = pd.DataFrame(
        {
            "amount": [10, None, 20],
            "region": ["North", "South", "North"],
            "count": [1, 2, 1],
        }
    )
    datasets = {"sales": SimpleNamespace(file_name="sales.csv", dataframe=dataframe)}

    snapshot = build_dashboard_snapshot(datasets, "sales")

    assert snapshot.dataset_count == 1
    assert snapshot.records == 3
    assert snapshot.columns == 3
    assert snapshot.missing_values == 1
    assert snapshot.duplicate_rows == 0
    assert snapshot.numerical_columns == 2
    assert snapshot.categorical_columns == 1
    assert snapshot.insights_generated == len(snapshot.findings)
    assert snapshot.dataset_summary.iloc[0]["Dataset"] == "sales.csv"


def test_dashboard_handles_empty_session() -> None:
    snapshot = build_dashboard_snapshot({}, None)

    assert snapshot.dataset_count == 0
    assert snapshot.active_dataset_name is None
    assert snapshot.dataset_summary.empty
    assert snapshot.findings == ()
