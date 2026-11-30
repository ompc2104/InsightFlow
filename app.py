"""InsightFlow Streamlit entry point."""

import plotly.express as px
import streamlit as st

from modules.upload import render_upload_page
from modules.profiling import render_profiling_page
from modules.cleaning import render_cleaning_page
from modules.eda import render_eda_page
from modules.anomaly_detection import render_anomaly_page
from modules.ai_analyst import render_ai_analyst_page
from modules.reports import render_reports_page
from modules.powerbi import render_powerbi_export_page, render_powerbi_guide_page
from services.dashboard_service import build_dashboard_snapshot
from utils.session_state import initialize_session_state


st.set_page_config(
    page_title="InsightFlow",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


def main() -> None:
    """Render the application shell and available feature pages."""
    st.title("InsightFlow")
    st.caption("Local-first data analytics assistant with optional AI analysis")

    initialize_session_state()
    datasets = st.session_state["datasets"]

    with st.sidebar:
        st.header("Navigation")
        section = st.radio(
            "Select a section",
            [
                "Home Dashboard",
                "Upload Dataset",
                "Data Profiling",
                "Data Cleaning",
                "Exploratory Data Analysis",
                "AI Data Analyst",
                "Anomaly Detection",
                "Reports and Exports",
                "Power BI Exports",
                "Power BI Guide",
            ],
            index=0,
        )

    if section == "Upload Dataset":
        render_upload_page()
        return
    if section == "Data Profiling":
        render_profiling_page()
        return
    if section == "Data Cleaning":
        render_cleaning_page()
        return
    if section == "Exploratory Data Analysis":
        render_eda_page()
        return
    if section == "Anomaly Detection":
        render_anomaly_page()
        return
    if section == "AI Data Analyst":
        render_ai_analyst_page()
        return
    if section == "Reports and Exports":
        render_reports_page()
        return
    if section == "Power BI Guide":
        render_powerbi_guide_page()
        return
    if section == "Power BI Exports":
        render_powerbi_export_page()
        return

    _render_dashboard(datasets)


def _render_dashboard(datasets: dict) -> None:
    """Render actual session and active-dataset facts on the home page."""
    snapshot = build_dashboard_snapshot(
        datasets, st.session_state.get("active_dataset_key")
    )
    st.header("Home Dashboard")
    if snapshot.active_dataset_name:
        st.caption(f"Active dataset: {snapshot.active_dataset_name}")
    else:
        st.info("Upload a dataset to populate the dashboard with real metrics.")

    metric_columns = st.columns(7)
    metric_columns[0].metric("Datasets", f"{snapshot.dataset_count:,}")
    metric_columns[1].metric("Records", f"{snapshot.records:,}")
    metric_columns[2].metric("Columns", f"{snapshot.columns:,}")
    metric_columns[3].metric("Missing values", f"{snapshot.missing_values:,}")
    metric_columns[4].metric("Duplicates", f"{snapshot.duplicate_rows:,}")
    metric_columns[5].metric("Numerical", f"{snapshot.numerical_columns:,}")
    metric_columns[6].metric("Categorical", f"{snapshot.categorical_columns:,}")

    if snapshot.dataset_summary.empty:
        return

    st.subheader("Dataset overview")
    st.dataframe(snapshot.dataset_summary, use_container_width=True, hide_index=True)
    chart_data = snapshot.dataset_summary.melt(
        id_vars=["Dataset"],
        value_vars=["Missing values", "Duplicate rows"],
        var_name="Quality measure",
        value_name="Count",
    )
    st.plotly_chart(
        px.bar(
            chart_data,
            x="Dataset",
            y="Count",
            color="Quality measure",
            barmode="group",
            title="Data-quality signals by dataset",
        ),
        use_container_width=True,
    )

    findings_column, activity_column = st.columns(2)
    with findings_column:
        st.subheader(f"Calculated insights ({snapshot.insights_generated:,})")
        for finding in snapshot.findings:
            st.write(f"- {finding}")
    with activity_column:
        st.subheader("Recent activity")
        activity_log = st.session_state.get("activity_log", [])
        if not activity_log:
            st.info("No activity recorded in this session yet.")
        else:
            for entry in activity_log[:8]:
                st.caption(f"{entry['timestamp']} - {entry['message']}")


if __name__ == "__main__":
    main()

