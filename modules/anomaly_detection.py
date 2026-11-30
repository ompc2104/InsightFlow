"""Interactive anomaly detection page."""

from __future__ import annotations

from io import BytesIO

import plotly.express as px
import streamlit as st

from services.anomaly_service import AnomalyDetectionError, AnomalyResult, detect_anomalies
from utils.ui import dataset_label, empty_state, page_header, style_figure


def _render_anomaly_chart(result: AnomalyResult) -> None:
    """Render a simple chart using the first one or two selected features."""
    data = result.scored_data
    columns = result.selected_columns
    if len(columns) >= 2:
        figure = px.scatter(
            data,
            x=columns[0],
            y=columns[1],
            color="Anomaly",
            hover_data=["Source row", "Anomaly score"],
            title="Potential anomalies by selected features",
        )
    else:
        figure = px.scatter(
            data,
            x="Source row",
            y=columns[0],
            color="Anomaly",
            hover_data=["Anomaly score"],
            title=f"Potential anomalies in {columns[0]}",
        )
        st.plotly_chart(style_figure(figure), use_container_width=True)


def render_anomaly_page() -> None:
    """Render Isolation Forest controls, results, chart, and download."""
    page_header(
        "Find the unexpected",
        "Anomaly Detection",
        "Use statistical signals to surface unusual records for human review.",
    )
    st.warning(
        "Anomaly flags are statistical indicators of unusual records. They do not "
        "prove an error, fraud, or business problem."
    )
    datasets = st.session_state.get("datasets", {})
    if not datasets:
        empty_state("No dataset to scan", "Upload a dataset with numeric features to run anomaly detection.")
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
    numeric_columns = list(dataframe.select_dtypes(include="number").columns)
    if not numeric_columns:
        st.info("This dataset has no numeric columns for Isolation Forest.")
        return

    selected_columns = st.multiselect(
        "Numeric features",
        numeric_columns,
        default=numeric_columns[: min(2, len(numeric_columns))],
    )
    contamination = st.slider(
        "Expected anomaly proportion",
        min_value=0.01,
        max_value=0.50,
        value=0.05,
        step=0.01,
        help="This controls how many records the model is expected to flag.",
    )
    if st.button("Detect potential anomalies", type="primary"):
        try:
            result = detect_anomalies(dataframe, selected_columns, contamination)
            st.session_state.setdefault("anomaly_results", {})[selected_key] = result
        except AnomalyDetectionError as error:
            st.error(str(error))

    result = st.session_state.get("anomaly_results", {}).get(selected_key)
    if result is None:
        st.info("Choose features and run detection to see results.")
        return

    metric_columns = st.columns(3)
    metric_columns[0].metric("Records analyzed", f"{len(result.scored_data):,}")
    metric_columns[1].metric("Potential anomalies", f"{len(result.flagged_rows):,}")
    metric_columns[2].metric("Features", f"{len(result.selected_columns):,}")
    st.caption(f"{len(result.flagged_rows) / max(len(result.scored_data), 1):.1%} of records flagged for review")
    st.progress(min(len(result.flagged_rows) / max(len(result.scored_data), 1), 1.0))
    _render_anomaly_chart(result)
    st.subheader("Flagged records")
    st.dataframe(result.flagged_rows, use_container_width=True, hide_index=True)
    csv_buffer = BytesIO()
    result.scored_data.to_csv(csv_buffer, index=False)
    st.download_button(
        "Download anomaly report",
        data=csv_buffer.getvalue(),
        file_name="anomaly_report.csv",
        mime="text/csv",
    )

