"""Tests for safe dataframe cleaning operations."""

import pandas as pd
import pytest

from services.cleaning_service import (
    CleaningError,
    convert_column_type,
    fill_missing_categorical,
    fill_missing_numeric,
    filter_rows,
    remove_columns,
    remove_duplicate_rows,
    rename_column,
)


@pytest.fixture
def dataframe() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "amount": [10.0, None, 30.0, 30.0],
            "category": ["A", None, "B", "B"],
            "label": ["keep", "drop", "keep", "keep"],
        }
    )


def test_numeric_and_categorical_fills_preserve_original(dataframe: pd.DataFrame) -> None:
    original = dataframe.copy(deep=True)
    numeric = fill_missing_numeric(dataframe, ["amount"], "median")
    cleaned = fill_missing_categorical(numeric, ["category"], "Unknown")

    assert cleaned["amount"].isna().sum() == 0
    assert cleaned["category"].isna().sum() == 0
    pd.testing.assert_frame_equal(dataframe, original)


def test_duplicates_columns_rename_and_filter(dataframe: pd.DataFrame) -> None:
    deduplicated = remove_duplicate_rows(dataframe)
    renamed = rename_column(deduplicated, "amount", "revenue")
    filtered = filter_rows(renamed, "revenue", "greater than", "15")

    assert len(deduplicated) == 3
    assert "revenue" in renamed.columns
    assert filtered["revenue"].tolist() == [30.0]


def test_type_conversion_handles_invalid_values(dataframe: pd.DataFrame) -> None:
    dataframe["amount"] = pd.Series(["10", "not-a-number", "30", "30"], dtype="string")
    converted = convert_column_type(dataframe, "amount", "numeric")
    assert pd.isna(converted.loc[1, "amount"])
    assert converted["amount"].dtype.kind in "fi"


def test_remove_columns_rejects_removing_everything(dataframe: pd.DataFrame) -> None:
    with pytest.raises(CleaningError, match="At least one column"):
        remove_columns(dataframe, list(dataframe.columns))

