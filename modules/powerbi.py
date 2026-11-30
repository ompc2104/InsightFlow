"""Power BI export and connection-guide pages."""

from __future__ import annotations

import streamlit as st

from services.powerbi_service import build_powerbi_exports, powerbi_package_bytes
from utils.ui import dataset_label, empty_state, page_header


def _dataset_selector() -> tuple[str, object] | None:
    datasets = st.session_state.get("datasets", {})
    if not datasets:
        empty_state("No Power BI source yet", "Upload a dataset to prepare tidy tables for Power BI Desktop.")
        return None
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
    cleaned = st.session_state.get("cleaned_datasets", {}).get(selected_key)
    use_cleaned = bool(cleaned is not None and st.checkbox("Use cleaned working copy", value=True, key="powerbi_use_cleaned"))
    return selected_key, cleaned if use_cleaned else loaded.dataframe


def render_powerbi_export_page() -> None:
    """Render Power BI tables and a downloadable ZIP package."""
    page_header(
        "Connect your insights",
        "Power BI Exports",
        "Download tidy, dataset-agnostic tables designed for Power BI Desktop.",
    )
    selection = _dataset_selector()
    if selection is None:
        return
    selected_key, dataframe = selection
    anomaly_result = st.session_state.get("anomaly_results", {}).get(selected_key)
    bundle = build_powerbi_exports(dataframe, anomaly_result)

    st.write("These tidy CSV tables are designed to be imported into Power BI Desktop.")
    tab_names = ["KPI summary", "Monthly trend", "Category analysis", "Cleaned data"]
    tabs = st.tabs(tab_names)
    tables = [bundle.kpi_summary, bundle.monthly_trend, bundle.category_analysis, bundle.cleaned_data]
    for tab, table in zip(tabs, tables):
        with tab:
            if table.empty:
                st.info("No rows are available for this export table.")
            else:
                st.dataframe(table.head(500), use_container_width=True, hide_index=True)

    st.download_button(
        "Download Power BI export package",
        data=powerbi_package_bytes(bundle),
        file_name="insightflow_powerbi_exports.zip",
        mime="application/zip",
    )


def render_powerbi_guide_page() -> None:
    """Render a concise Power BI Desktop connection guide."""
    page_header(
        "Connect with confidence",
        "Power BI Guide",
        "A short path from exported tables to a clear, maintainable Power BI model.",
    )
    st.markdown(
        """### Connect the exported tables

1. Open **Power BI Desktop** and select **Get data → Text/CSV**.
2. Extract the downloaded ZIP package and import `cleaned_data.csv`.
3. Import `kpi_summary.csv`, `monthly_trend.csv`, and `category_analysis.csv` as separate tables.
4. In Model view, relate tables through their documented fields where appropriate. Keep `Metric` and `Column` as descriptive dimensions in the KPI table.
5. Build KPI cards from `kpi_summary`, trend visuals from `monthly_trend`, and slicers from `category_analysis`.
6. If present, import `anomaly_report.csv` and use the `Anomaly` field as a filter or legend.

The exports are dataset-agnostic: InsightFlow does not assume that a dataset contains revenue, sales, or a particular primary KPI. Validate business definitions before publishing a dashboard.
"""
    )

