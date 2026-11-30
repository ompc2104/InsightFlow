"""Downloadable CSV, Excel, and PDF report builders."""

from __future__ import annotations

from io import BytesIO

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from services.anomaly_service import AnomalyResult
from services.insights_service import BusinessInsights


def dataframe_csv_bytes(dataframe: pd.DataFrame) -> bytes:
    """Serialize a dataframe as UTF-8 CSV bytes."""
    return dataframe.to_csv(index=False).encode("utf-8")


def excel_report_bytes(
    dataframe: pd.DataFrame,
    insights: BusinessInsights,
    anomaly_result: AnomalyResult | None = None,
) -> bytes:
    """Build a multi-sheet Excel report in memory."""
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        pd.DataFrame(
            {
                "Metric": ["Rows", "Columns", "Missing values", "Duplicate rows"],
                "Value": [insights.row_count, insights.column_count, insights.missing_total, insights.duplicate_count],
            }
        ).to_excel(writer, sheet_name="Summary", index=False)
        insights.numeric_metrics.to_excel(writer, sheet_name="Numeric metrics", index=False)
        insights.top_categories.to_excel(writer, sheet_name="Top categories", index=False)
        dataframe.to_excel(writer, sheet_name="Dataset", index=False)
        if anomaly_result is not None:
            anomaly_result.scored_data.to_excel(writer, sheet_name="Anomalies", index=False)
    return buffer.getvalue()


def pdf_report_bytes(
    dataset_name: str,
    insights: BusinessInsights,
    anomaly_result: AnomalyResult | None = None,
) -> bytes:
    """Build a concise PDF executive summary in memory."""
    buffer = BytesIO()
    document = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=0.6 * inch, leftMargin=0.6 * inch)
    styles = getSampleStyleSheet()
    story = [
        Paragraph("InsightFlow Executive Summary", styles["Title"]),
        Paragraph(f"Dataset: {dataset_name}", styles["Normal"]),
        Spacer(1, 12),
    ]
    summary_rows = [
        ["Metric", "Value"],
        ["Rows", f"{insights.row_count:,}"],
        ["Columns", f"{insights.column_count:,}"],
        ["Missing values", f"{insights.missing_total:,}"],
        ["Duplicate rows", f"{insights.duplicate_count:,}"],
    ]
    if anomaly_result is not None:
        summary_rows.append(["Potential anomalies", f"{len(anomaly_result.flagged_rows):,}"])
    table = Table(summary_rows, colWidths=[2.3 * inch, 1.4 * inch])
    table.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f4e79")), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white), ("GRID", (0, 0), (-1, -1), 0.25, colors.grey), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    story.extend([table, Spacer(1, 14), Paragraph("Key findings", styles["Heading2"])])
    story.extend(Paragraph(f"• {finding}", styles["BodyText"]) for finding in insights.findings)
    story.extend([Spacer(1, 10), Paragraph("Recommendations", styles["Heading2"])])
    story.extend(Paragraph(f"• {recommendation}", styles["BodyText"]) for recommendation in insights.recommendations)
    document.build(story)
    return buffer.getvalue()

