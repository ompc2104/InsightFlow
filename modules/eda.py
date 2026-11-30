"""Interactive exploratory data analysis page."""

from __future__ import annotations

import streamlit as st

from services.eda_service import EDAError, build_figure
from utils.ui import dataset_label, empty_state, page_header, style_figure


def render_eda_page() -> None:
    """Render chart controls and an interactive Plotly visualization."""
    page_header(
        "Discover patterns",
        "Exploratory Data Analysis",
        "Build interactive charts from the active dataset and explore relationships at a glance.",
    )
    datasets = st.session_state.get("datasets", {})
    if not datasets:
        empty_state("No dataset to explore", "Upload a dataset to unlock interactive visual analysis.")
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
    dataframe = datasets[selected_key].dataframe

    st.subheader("Chart controls")
    chart_type = st.selectbox(
        "Chart type",
        ["Histogram", "Bar chart", "Line chart", "Scatter plot", "Box plot", "Correlation heatmap"],
    )
    numeric_columns = list(dataframe.select_dtypes(include="number").columns)
    all_columns = list(dataframe.columns)

    if chart_type == "Correlation heatmap":
        x_column = y_column = color_column = None
    else:
        default_x = numeric_columns[0] if numeric_columns else all_columns[0]
        x_column = st.selectbox("X-axis", all_columns, index=all_columns.index(default_x))
        y_column: str | None = None
        color_column: str | None = None
        if chart_type in {"Line chart", "Scatter plot", "Box plot"}:
            default_y = numeric_columns[1] if len(numeric_columns) > 1 else (numeric_columns[0] if numeric_columns else all_columns[0])
            y_column = st.selectbox("Y-axis", all_columns, index=all_columns.index(default_y))
        elif chart_type == "Bar chart":
            y_options = ["(count)"] + numeric_columns
            selected_y = st.selectbox("Y-axis (optional)", y_options)
            y_column = None if selected_y == "(count)" else selected_y
        color_options = ["(none)"] + all_columns
        selected_color = st.selectbox("Color grouping (optional)", color_options)
        color_column = None if selected_color == "(none)" else selected_color

    try:
        figure = build_figure(dataframe, chart_type, x_column, y_column, color_column)
    except EDAError as error:
        st.warning(str(error))
        return
    st.plotly_chart(style_figure(figure), use_container_width=True)
    st.caption("Charts are calculated from the uploaded dataframe and are not saved automatically.")

