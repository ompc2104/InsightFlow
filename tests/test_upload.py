"""Tests for Phase 2 dataset upload and validation."""

from io import BytesIO

import pandas as pd
import pytest

from utils.file_handler import get_excel_sheet_names, load_dataset
from utils.validators import DatasetLimits, DatasetValidationError, validate_dataframe


class Upload(BytesIO):
    def __init__(self, content: bytes, name: str):
        super().__init__(content)
        self.name = name


def test_load_csv_with_utf8_bom() -> None:
    upload = Upload("name,amount\nA,10\nB,20\n".encode("utf-8-sig"), "sales.csv")
    loaded = load_dataset(upload)
    assert loaded.sheet_name is None
    assert loaded.dataframe.to_dict("records") == [
        {"name": "A", "amount": 10},
        {"name": "B", "amount": 20},
    ]


def test_load_excel_sheet() -> None:
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        pd.DataFrame({"value": [1, 2]}).to_excel(writer, sheet_name="Data", index=False)
        pd.DataFrame({"value": [3]}).to_excel(writer, sheet_name="Other", index=False)
    upload = Upload(buffer.getvalue(), "workbook.xlsx")
    assert get_excel_sheet_names(upload) == ["Data", "Other"]
    loaded = load_dataset(upload, sheet_name="Other")
    assert loaded.sheet_name == "Other"
    assert loaded.dataframe["value"].tolist() == [3]


def test_reject_empty_dataset() -> None:
    with pytest.raises(DatasetValidationError, match="no rows"):
        load_dataset(Upload(b"name,amount\n", "empty.csv"))


def test_reject_unsupported_type() -> None:
    with pytest.raises(DatasetValidationError, match="Unsupported"):
        load_dataset(Upload(b"not really data", "notes.txt"))


def test_reject_row_limit() -> None:
    dataframe = pd.DataFrame({"value": [1, 2, 3]})
    with pytest.raises(DatasetValidationError, match="limit"):
        validate_dataframe(dataframe, DatasetLimits(max_rows=2))

