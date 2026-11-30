"""Dataset upload and preview page."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from config.settings import settings
from utils.file_handler import get_excel_sheet_names, load_dataset
from utils.session_state import record_activity
from utils.ui import empty_state, page_header
from utils.validators import DatasetValidationError


def _dataset_key(file_name: str, sheet_name: str | None) -> str:
    return f"{file_name}::{sheet_name or ''}"


def render_upload_page() -> None:
    """Render upload controls, validation feedback, and a dataset preview."""
    page_header(
        "Data intake",
        "Upload Dataset",
        "Bring in a CSV or Excel workbook and keep the original data safely in session memory.",
    )
    st.markdown(
        '<div class="if-upload-hero"><div class="if-upload-title">Drop a dataset to get started</div>'
        '<div class="if-upload-copy">CSV, XLSX, and XLSM are supported. Files are validated before analysis and never written to disk.</div></div>',
        unsafe_allow_html=True,
    )
    st.caption(
        f"Supported formats: CSV, XLSX, XLSM · Maximum size: "
        f"{settings.max_upload_size_mb} MB · Maximum rows: {settings.max_rows:,}"
    )

    uploaded_file = st.file_uploader(
        "Choose a dataset",
        type=["csv", "xlsx", "xlsm"],
        help="Files are parsed in memory and are not written to disk during upload.",
    )
    if uploaded_file is None:
        empty_state("Your workspace is ready", "Choose a file above to see worksheet options and a safe preview.")
        return

    sheet_name: str | None = None
    if uploaded_file.name.lower().endswith((".xlsx", ".xlsm")):
        try:
            sheet_names = get_excel_sheet_names(uploaded_file)
        except DatasetValidationError as error:
            st.error(str(error))
            return
        sheet_name = st.selectbox("Select a worksheet", sheet_names)

    if st.button("Load dataset", type="primary"):
        try:
            loaded = load_dataset(uploaded_file, sheet_name=sheet_name)
        except (DatasetValidationError, ValueError, OSError) as error:
            st.error(f"Dataset could not be loaded: {error}")
            return

        datasets = st.session_state.setdefault("datasets", {})
        key = _dataset_key(loaded.file_name, loaded.sheet_name)
        datasets[key] = loaded
        st.session_state["active_dataset_key"] = key
        record_activity(f"Loaded {loaded.file_name} ({len(loaded.dataframe):,} rows)")
        st.success(f"Loaded {loaded.file_name}")

    active_key = st.session_state.get("active_dataset_key")
    datasets = st.session_state.get("datasets", {})
    if active_key not in datasets:
        return

    loaded = datasets[active_key]
    dataframe = loaded.dataframe
    st.subheader("Dataset preview")
    metric_columns = st.columns(4)
    metric_columns[0].metric("Rows", f"{len(dataframe):,}")
    metric_columns[1].metric("Columns", f"{len(dataframe.columns):,}")
    metric_columns[2].metric("Missing values", f"{int(dataframe.isna().sum().sum()):,}")
    metric_columns[3].metric("Duplicate rows", f"{int(dataframe.duplicated().sum()):,}")

    with st.expander("Column types", expanded=True):
        st.dataframe(
            pd.DataFrame(
                {
                    "Column": dataframe.columns,
                    "Data type": [str(dtype) for dtype in dataframe.dtypes],
                    "Non-null values": dataframe.notna().sum().values,
                    "Unique values": dataframe.nunique(dropna=True).values,
                }
            ),
            use_container_width=True,
            hide_index=True,
        )

    st.dataframe(dataframe.head(100), use_container_width=True, hide_index=True)

