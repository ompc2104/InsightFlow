"""Automated data profiling page."""

from __future__ import annotations

import streamlit as st

from services.profiling_service import profile_dataset
from utils.ui import dataset_label, empty_state, page_header


def render_profiling_page() -> None:
    """Render calculated dataset quality and descriptive statistics."""
    page_header(
        "Understand your data",
        "Data Profiling",
        "Inspect schema quality, distributions, missingness, and numeric relationships.",
    )
    datasets = st.session_state.get("datasets", {})
    if not datasets:
        empty_state("No dataset to profile", "Upload a CSV or Excel file to generate a profile.")
        return

    keys = list(datasets)
    active_key = st.session_state.get("active_dataset_key")
    default_index = keys.index(active_key) if active_key in keys else 0
    selected_key = st.selectbox(
        "Dataset",
        keys,
        index=default_index,
        format_func=dataset_label,
    )
    st.session_state["active_dataset_key"] = selected_key
    loaded = datasets[selected_key]
    profile = profile_dataset(loaded.dataframe)

    metric_columns = st.columns(5)
    metric_columns[0].metric("Rows", f"{profile.row_count:,}")
    metric_columns[1].metric("Columns", f"{profile.column_count:,}")
    metric_columns[2].metric("Missing values", f"{profile.missing_total:,}")
    metric_columns[3].metric("Duplicate rows", f"{profile.duplicate_count:,}")
    metric_columns[4].metric("Detected dates", f"{len(profile.date_columns):,}")

    overview, numeric, categorical, relationships = st.tabs(
        ["Column overview", "Numeric statistics", "Categorical distributions", "Correlations"]
    )
    with overview:
        st.dataframe(profile.column_summary, use_container_width=True, hide_index=True)
        if profile.date_columns:
            st.caption("Date-like columns: " + ", ".join(profile.date_columns))
    with numeric:
        if profile.numeric_statistics.empty:
            st.info("No numeric columns were detected.")
        else:
            st.dataframe(profile.numeric_statistics, use_container_width=True, hide_index=True)
    with categorical:
        if not profile.categorical_distributions:
            st.info("No categorical columns were detected.")
        else:
            for column, distribution in profile.categorical_distributions.items():
                st.subheader(column)
                st.dataframe(distribution, use_container_width=True, hide_index=True)
    with relationships:
        if profile.correlations.empty:
            st.info("At least two numeric columns are required for correlations.")
        else:
            st.dataframe(profile.correlations, use_container_width=True)

