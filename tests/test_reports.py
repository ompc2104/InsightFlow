"""Tests for business insights and report exports."""

from io import BytesIO

import pandas as pd
from openpyxl import load_workbook

from services.insights_service import generate_business_insights
from services.report_service import dataframe_csv_bytes, excel_report_bytes, pdf_report_bytes


def test_business_insights_are_dataset_agnostic() -> None:
    dataframe = pd.DataFrame({"amount": [1, 2, 3, None], "region": ["N", "S", "S", "N"]})
    insights = generate_business_insights(dataframe)

    assert insights.row_count == 4
    assert insights.missing_total == 1
    assert insights.duplicate_count == 0
    assert any("numeric columns" in finding for finding in insights.findings)
    assert insights.top_categories.iloc[0]["Top value"] == "N"


def test_report_builders_return_readable_bytes() -> None:
    dataframe = pd.DataFrame({"amount": [1, 2], "region": ["N", "S"]})
    insights = generate_business_insights(dataframe)
    csv_data = dataframe_csv_bytes(dataframe)
    excel_data = excel_report_bytes(dataframe, insights)
    pdf_data = pdf_report_bytes("sample.csv", insights)

    assert b"amount,region" in csv_data
    workbook = load_workbook(BytesIO(excel_data), read_only=True)
    assert {"Summary", "Numeric metrics", "Top categories", "Dataset"}.issubset(workbook.sheetnames)
    assert pdf_data.startswith(b"%PDF")

