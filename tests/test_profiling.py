"""Tests for deterministic profiling calculations."""

import pandas as pd

from services.profiling_service import profile_dataset


def test_profile_calculates_quality_and_numeric_statistics() -> None:
    dataframe = pd.DataFrame(
        {
            "sales": [100, 200, 200, None],
            "cost": [60, 100, 100, 80],
            "region": ["North", "South", "South", "North"],
            "date": ["2025-01-01", "2025-01-02", "2025-01-03", "2025-01-04"],
        }
    )
    profile = profile_dataset(dataframe)

    assert profile.row_count == 4
    assert profile.column_count == 4
    assert profile.missing_total == 1
    assert profile.duplicate_count == 0
    assert profile.date_columns == ["date"]
    assert profile.numeric_statistics.loc[0, "Column"] == "sales"
    assert profile.numeric_statistics.loc[0, "Median"] == 200.0
    assert profile.correlations.loc["sales", "cost"] > 0.9


def test_profile_lists_top_categorical_values_and_does_not_mutate_input() -> None:
    dataframe = pd.DataFrame({"category": ["A", "A", "B"], "value": [1, 2, 3]})
    original = dataframe.copy(deep=True)
    profile = profile_dataset(dataframe)

    distribution = profile.categorical_distributions["category"]
    assert distribution.iloc[0]["Value"] == "A"
    assert distribution.iloc[0]["Count"] == 2
    pd.testing.assert_frame_equal(dataframe, original)


def test_profile_handles_dataset_without_numeric_or_categorical_columns() -> None:
    dataframe = pd.DataFrame({"when": pd.to_datetime(["2025-01-01", "2025-01-02"])})
    profile = profile_dataset(dataframe)

    assert profile.numeric_statistics.empty
    assert profile.categorical_distributions == {}
    assert profile.correlations.empty

