"""Safe CSV and Excel loading helpers."""

from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
from typing import BinaryIO

import pandas as pd

from config.settings import settings
from utils.validators import (
    DatasetLimits,
    DatasetValidationError,
    validate_dataframe,
    validate_sheet_name,
    validate_upload_bytes,
)


@dataclass(frozen=True)
class LoadedDataset:
    """A validated dataframe and the metadata needed to display it."""

    file_name: str
    sheet_name: str | None
    dataframe: pd.DataFrame


def _limits() -> DatasetLimits:
    return DatasetLimits(
        max_upload_size_mb=settings.max_upload_size_mb,
        max_rows=settings.max_rows,
    )


def _read_bytes(uploaded_file: BinaryIO) -> tuple[str, bytes]:
    """Read an uploaded file while supporting Streamlit and file-like objects."""
    file_name = str(getattr(uploaded_file, "name", "uploaded_file"))
    content = uploaded_file.getvalue() if hasattr(uploaded_file, "getvalue") else uploaded_file.read()
    if not isinstance(content, bytes):
        content = bytes(content)
    return file_name, content


def get_excel_sheet_names(uploaded_file: BinaryIO) -> list[str]:
    """Return workbook sheet names without loading a sheet into a dataframe."""
    file_name, content = _read_bytes(uploaded_file)
    limits = _limits()
    validate_upload_bytes(file_name, len(content), limits)
    if not file_name.lower().endswith((".xlsx", ".xlsm")):
        raise DatasetValidationError("Sheet selection is available only for Excel files.")
    return pd.ExcelFile(BytesIO(content)).sheet_names


def _read_csv(content: bytes) -> pd.DataFrame:
    errors: list[str] = []
    for encoding in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            return pd.read_csv(BytesIO(content), encoding=encoding)
        except UnicodeDecodeError as error:
            errors.append(str(error))
    raise DatasetValidationError(
        "Could not decode the CSV file. Try saving it as UTF-8 CSV. "
        + " ".join(errors[-1:])
    )


def load_dataset(uploaded_file: BinaryIO, sheet_name: str | None = None) -> LoadedDataset:
    """Load and validate a CSV or Excel upload without writing it to disk."""
    file_name, content = _read_bytes(uploaded_file)
    limits = _limits()
    validate_upload_bytes(file_name, len(content), limits)

    if file_name.lower().endswith(".csv"):
        dataframe = _read_csv(content)
        selected_sheet = None
    else:
        workbook = pd.ExcelFile(BytesIO(content))
        available_sheets = workbook.sheet_names
        selected_sheet = sheet_name or available_sheets[0]
        validate_sheet_name(selected_sheet, available_sheets)
        dataframe = pd.read_excel(workbook, sheet_name=selected_sheet)

    validate_dataframe(dataframe, limits)
    return LoadedDataset(
        file_name=file_name,
        sheet_name=selected_sheet,
        dataframe=dataframe,
    )

