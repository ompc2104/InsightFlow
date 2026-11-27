"""Validation rules for uploaded datasets."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd


class DatasetValidationError(ValueError):
    """Raised when an uploaded dataset cannot be safely analyzed."""


@dataclass(frozen=True)
class DatasetLimits:
    """Resource limits applied before a dataset enters the application."""

    max_upload_size_mb: int = 100
    max_rows: int = 1_000_000

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024


def validate_upload_bytes(file_name: str, file_size: int, limits: DatasetLimits) -> None:
    """Validate file type and size before parsing its contents."""
    suffix = file_name.lower().rsplit(".", 1)[-1] if "." in file_name else ""
    if suffix not in {"csv", "xlsx", "xlsm"}:
        raise DatasetValidationError("Unsupported file type. Upload a CSV or Excel file.")
    if file_size <= 0:
        raise DatasetValidationError("The uploaded file is empty.")
    if file_size > limits.max_upload_bytes:
        raise DatasetValidationError(
            f"The file exceeds the {limits.max_upload_size_mb} MB upload limit."
        )


def validate_dataframe(dataframe: pd.DataFrame, limits: DatasetLimits) -> None:
    """Validate basic dataframe shape and schema assumptions."""
    if dataframe.empty:
        raise DatasetValidationError("The dataset has no rows to analyze.")
    if dataframe.shape[1] == 0:
        raise DatasetValidationError("The dataset has no columns.")
    if dataframe.shape[0] > limits.max_rows:
        raise DatasetValidationError(
            f"The dataset has {dataframe.shape[0]:,} rows; the limit is "
            f"{limits.max_rows:,}."
        )
    if any(str(column).strip() == "" for column in dataframe.columns):
        raise DatasetValidationError("Every column must have a name.")
    if dataframe.columns.duplicated().any():
        duplicates = dataframe.columns[dataframe.columns.duplicated()].tolist()
        raise DatasetValidationError(
            f"Duplicate column names are not supported: {duplicates}."
        )


def validate_sheet_name(sheet_name: Any, available_sheets: list[str]) -> None:
    """Ensure a requested Excel sheet exists in the workbook."""
    if sheet_name not in available_sheets:
        raise DatasetValidationError(
            f"Sheet '{sheet_name}' was not found in the workbook."
        )

