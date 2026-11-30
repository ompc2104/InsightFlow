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
from utils.ui import apply_ui_theme, page_header, style_figure


st.set_page_config(
    page_title="InsightFlow",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


def main() -> None:
    """Render the application shell and available feature pages."""
    initialize_session_state()
    apply_ui_theme()
    datasets = st.session_state["datasets"]

    with st.sidebar:
        st.markdown(
            '<div class="if-brand"><span class="if-brand-mark">✦</span>'
            '<span class="if-brand-name">InsightFlow</span></div>',
            unsafe_allow_html=True,
        )
        st.markdown('<div class="if-sidebar-caption">Your personal analytics workspace</div>', unsafe_allow_html=True)
        st.divider()
        section = st.radio(
            "Workspace",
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
    page_header(
        "Overview",
        "Home Dashboard",
        "A live view of your datasets, quality signals, and calculated insights.",
    )
    if snapshot.active_dataset_name:
        st.caption(f"Active dataset: {snapshot.active_dataset_name}")
    else:
        st.info("Upload a dataset to populate the dashboard with real metrics.")

    # Split the KPI grid into two rows so values remain readable on laptop screens.
    primary_metrics = st.columns(4)
    primary_metrics[0].metric("Datasets", f"{snapshot.dataset_count:,}")
    primary_metrics[1].metric("Records", f"{snapshot.records:,}")
    primary_metrics[2].metric("Columns", f"{snapshot.columns:,}")
    primary_metrics[3].metric("Calculated insights", f"{snapshot.insights_generated:,}")

    quality_metrics = st.columns(3)
    quality_metrics[0].metric("Missing values", f"{snapshot.missing_values:,}")
    quality_metrics[1].metric("Duplicate rows", f"{snapshot.duplicate_rows:,}")
    quality_metrics[2].metric(
        "Numeric / categorical",
        f"{snapshot.numerical_columns:,} / {snapshot.categorical_columns:,}",
    )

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
        style_figure(px.bar(
            chart_data,
            x="Dataset",
            y="Count",
            color="Quality measure",
            barmode="group",
            title="Data-quality signals by dataset",
        )),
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

