"""Safe, deterministic dataframe cleaning operations."""

from __future__ import annotations

from typing import Any

import pandas as pd


class CleaningError(ValueError):
    """Raised when a requested cleaning operation is invalid."""


def _copy(dataframe: pd.DataFrame) -> pd.DataFrame:
    """Return a deep copy so the uploaded original is never mutated."""
    return dataframe.copy(deep=True)


def remove_duplicate_rows(dataframe: pd.DataFrame) -> pd.DataFrame:
    """Remove duplicate records while preserving the first occurrence."""
    return _copy(dataframe).drop_duplicates(ignore_index=True)


def fill_missing_numeric(
    dataframe: pd.DataFrame, columns: list[str], strategy: str
) -> pd.DataFrame:
    """Fill selected numeric columns using their mean or median."""
    if strategy not in {"mean", "median"}:
        raise CleaningError("Numeric fill strategy must be 'mean' or 'median'.")
    result = _copy(dataframe)
    for column in columns:
        if column not in result.columns:
            raise CleaningError(f"Column '{column}' does not exist.")
        if not pd.api.types.is_numeric_dtype(result[column]):
            raise CleaningError(f"Column '{column}' is not numeric.")
        if result[column].notna().sum() == 0:
            raise CleaningError(f"Column '{column}' has no values to calculate a fill value.")
        fill_value = result[column].mean() if strategy == "mean" else result[column].median()
        result[column] = result[column].fillna(fill_value)
    return result


def fill_missing_categorical(
    dataframe: pd.DataFrame, columns: list[str], value: str | None = None
) -> pd.DataFrame:
    """Fill selected categorical columns with a custom value or mode."""
    result = _copy(dataframe)
    for column in columns:
        if column not in result.columns:
            raise CleaningError(f"Column '{column}' does not exist.")
        fill_value = value
        if fill_value is None:
            modes = result[column].mode(dropna=True)
            if modes.empty:
                raise CleaningError(f"Column '{column}' has no value to use as its mode.")
            fill_value = modes.iloc[0]
        result[column] = result[column].fillna(fill_value)
    return result


def rename_column(dataframe: pd.DataFrame, old_name: str, new_name: str) -> pd.DataFrame:
    """Rename one column while keeping the resulting schema unique."""
    if old_name not in dataframe.columns:
        raise CleaningError(f"Column '{old_name}' does not exist.")
    new_name = new_name.strip()
    if not new_name:
        raise CleaningError("The new column name cannot be empty.")
    if new_name != old_name and new_name in dataframe.columns:
        raise CleaningError(f"Column '{new_name}' already exists.")
    result = _copy(dataframe)
    return result.rename(columns={old_name: new_name})


def remove_columns(dataframe: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    """Remove selected columns, rejecting an operation that removes everything."""
    missing = [column for column in columns if column not in dataframe.columns]
    if missing:
        raise CleaningError(f"Columns do not exist: {missing}.")
    if len(columns) >= len(dataframe.columns):
        raise CleaningError("At least one column must remain in the dataset.")
    return _copy(dataframe).drop(columns=columns)


def convert_column_type(
    dataframe: pd.DataFrame, column: str, target_type: str
) -> pd.DataFrame:
    """Convert one column using a fixed set of safe target types.

    Invalid numeric or datetime values become missing values and can be reviewed
    in the preview before the cleaned dataframe is downloaded.
    """
    allowed_types = {"string", "numeric", "integer", "datetime", "category"}
    if column not in dataframe.columns:
        raise CleaningError(f"Column '{column}' does not exist.")
    if target_type not in allowed_types:
        raise CleaningError(f"Target type must be one of: {sorted(allowed_types)}.")
    result = _copy(dataframe)
    if target_type == "string":
        result[column] = result[column].astype("string")
    elif target_type == "numeric":
        result[column] = pd.to_numeric(result[column], errors="coerce")
    elif target_type == "integer":
        result[column] = pd.to_numeric(result[column], errors="coerce").astype("Int64")
    elif target_type == "datetime":
        result[column] = pd.to_datetime(result[column], errors="coerce", format="mixed")
    else:
        result[column] = result[column].astype("category")
    return result


def filter_rows(
    dataframe: pd.DataFrame, column: str, operator: str, value: Any = None
) -> pd.DataFrame:
    """Filter rows through a validated operator set, without evaluating code."""
    if column not in dataframe.columns:
        raise CleaningError(f"Column '{column}' does not exist.")
    operators = {"equals", "not equals", "contains", "greater than", "less than", "is missing", "is not missing"}
    if operator not in operators:
        raise CleaningError(f"Operator must be one of: {sorted(operators)}.")
    series = dataframe[column]
    if operator == "is missing":
        mask = series.isna()
    elif operator == "is not missing":
        mask = series.notna()
    elif operator == "contains":
        mask = series.astype("string").str.contains(str(value), case=False, na=False, regex=False)
    elif operator in {"greater than", "less than"}:
        comparable = pd.to_numeric(series, errors="coerce")
        try:
            numeric_value = float(value)
        except (TypeError, ValueError) as error:
            raise CleaningError("Comparison filters require a numeric value.") from error
        mask = comparable > numeric_value if operator == "greater than" else comparable < numeric_value
    else:
        mask = series.eq(value) if operator == "equals" else series.ne(value)
    return _copy(dataframe.loc[mask].reset_index(drop=True))

