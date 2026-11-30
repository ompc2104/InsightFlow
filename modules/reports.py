"""Business insights and report downloads page."""

from __future__ import annotations

import streamlit as st

from services.insights_service import generate_business_insights
from services.report_service import dataframe_csv_bytes, excel_report_bytes, pdf_report_bytes
from utils.ui import dataset_label, empty_state, page_header


def render_reports_page() -> None:
    """Render deterministic insights and downloadable report formats."""
    page_header(
        "Turn analysis into action",
        "Reports and Exports",
        "Review calculated findings and download polished, shareable report formats.",
    )
    datasets = st.session_state.get("datasets", {})
    if not datasets:
        empty_state("No report source yet", "Upload a dataset to generate business insights and exports.")
        return

    keys = list(datasets)
    active_key = st.session_state.get("active_dataset_key")
    selected_key = st.selectbox(
        "Dataset",
        keys,
        index=keys.index(active_key) if active_key in keys else 0,
        format_func=dataset_label,
    )
    st.session_state["active_dataset_key"] = selected_key
    loaded = datasets[selected_key]
    dataframe = loaded.dataframe
    cleaned = st.session_state.get("cleaned_datasets", {}).get(selected_key)
    use_cleaned = bool(cleaned is not None and st.checkbox("Use cleaned working copy", value=True))
    report_dataframe = cleaned if use_cleaned else dataframe
    insights = generate_business_insights(report_dataframe)
    anomaly_result = st.session_state.get("anomaly_results", {}).get(selected_key)

    metric_columns = st.columns(4)
    metric_columns[0].metric("Rows", f"{insights.row_count:,}")
    metric_columns[1].metric("Columns", f"{insights.column_count:,}")
    metric_columns[2].metric("Missing values", f"{insights.missing_total:,}")
    metric_columns[3].metric("Duplicate rows", f"{insights.duplicate_count:,}")
    st.subheader("Key findings")
    for finding in insights.findings:
        st.write(f"• {finding}")
    st.subheader("Recommendations")
    for recommendation in insights.recommendations:
        st.write(f"• {recommendation}")

    with st.expander("Numeric metrics"):
        if insights.numeric_metrics.empty:
            st.info("No numeric metrics are available.")
        else:
            st.dataframe(insights.numeric_metrics, use_container_width=True, hide_index=True)
    with st.expander("Top categories"):
        if insights.top_categories.empty:
            st.info("No categorical summaries are available.")
        else:
            st.dataframe(insights.top_categories, use_container_width=True, hide_index=True)

    report_name = loaded.file_name.rsplit(".", 1)[0]
    st.subheader("Download reports")
    st.caption("Choose a format for sharing, further analysis, or archival.")
    download_columns = st.columns(3)
    download_columns[0].download_button("Download CSV", dataframe_csv_bytes(report_dataframe), f"{report_name}_processed.csv", "text/csv")
    download_columns[1].download_button("Download Excel report", excel_report_bytes(report_dataframe, insights, anomaly_result), f"{report_name}_report.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    download_columns[2].download_button("Download PDF summary", pdf_report_bytes(loaded.file_name, insights, anomaly_result), f"{report_name}_summary.pdf", "application/pdf")

