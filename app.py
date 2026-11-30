"""InsightFlow Streamlit entry point."""

import streamlit as st

from modules.upload import render_upload_page
from modules.profiling import render_profiling_page
from modules.cleaning import render_cleaning_page
from modules.eda import render_eda_page
from modules.anomaly_detection import render_anomaly_page
from modules.ai_analyst import render_ai_analyst_page
from modules.reports import render_reports_page
from modules.powerbi import render_powerbi_export_page, render_powerbi_guide_page


st.set_page_config(
    page_title="InsightFlow",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


def main() -> None:
    """Render the application shell and available feature pages."""
    st.title("InsightFlow")
    st.caption("GenAI-powered data analytics assistant")

    datasets = st.session_state.setdefault("datasets", {})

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

    active_dataset = datasets.get(st.session_state.get("active_dataset_key"))
    record_count = len(active_dataset.dataframe) if active_dataset else 0
    col1, col2, col3 = st.columns(3)
    col1.metric("Datasets", f"{len(datasets):,}")
    col2.metric("Records analyzed", f"{record_count:,}")
    col3.metric("Insights generated", "0")

    if section != "Home Dashboard":
        st.info(f"{section} will be implemented in a later phase.")


if __name__ == "__main__":
    main()

