"""Interactive data cleaning page."""

from __future__ import annotations

from io import BytesIO

import streamlit as st

from services.cleaning_service import (
    CleaningError,
    convert_column_type,
    fill_missing_categorical,
    fill_missing_numeric,
    filter_rows,
    remove_columns,
    remove_duplicate_rows,
    rename_column,
)
from utils.ui import dataset_label, empty_state, page_header


def _working_dataframe(dataset_key: str, original):
    cleaned = st.session_state.setdefault("cleaned_datasets", {})
    if dataset_key not in cleaned:
        cleaned[dataset_key] = original.dataframe.copy(deep=True)
    return cleaned[dataset_key]


def _set_working_dataframe(dataset_key: str, dataframe) -> None:
    st.session_state.setdefault("cleaned_datasets", {})[dataset_key] = dataframe


def _show_operation_error(error: CleaningError) -> None:
    st.error(f"Cleaning operation could not be applied: {error}")


def render_cleaning_page() -> None:
    """Render cleaning controls and a preview of the independent working copy."""
    page_header(
        "Prepare your data",
        "Data Cleaning",
        "Make reversible, transparent changes on a working copy while preserving the upload.",
    )
    datasets = st.session_state.get("datasets", {})
    if not datasets:
        empty_state("No dataset to clean", "Upload a dataset to activate the cleaning workspace.")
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
    dataframe = _working_dataframe(selected_key, loaded)

    st.caption("The uploaded original stays unchanged. Every operation applies to a working copy.")
    original_rows = len(loaded.dataframe)
    metric_columns = st.columns(4)
    metric_columns[0].metric("Original rows", f"{original_rows:,}")
    metric_columns[1].metric("Working rows", f"{len(dataframe):,}")
    metric_columns[2].metric("Working columns", f"{len(dataframe.columns):,}")
    metric_columns[3].metric("Missing values", f"{int(dataframe.isna().sum().sum()):,}")

    st.caption("Changes are applied only to the working copy and can be reviewed in the preview below.")
    missing_tab, structure_tab, filter_tab = st.tabs(
        ["Missing values and duplicates", "Columns and types", "Filter records"]
    )
    with missing_tab:
        numeric_missing = [
            column for column in dataframe.select_dtypes(include="number").columns
            if dataframe[column].isna().any()
        ]
        if numeric_missing:
            selected_numeric = st.multiselect("Numeric columns with missing values", numeric_missing)
            strategy = st.selectbox("Numeric fill strategy", ["mean", "median"])
            if st.button("Fill numeric missing values") and selected_numeric:
                try:
                    _set_working_dataframe(
                        selected_key, fill_missing_numeric(dataframe, selected_numeric, strategy)
                    )
                    st.success("Numeric missing values filled in the working copy.")
                    dataframe = st.session_state["cleaned_datasets"][selected_key]
                except CleaningError as error:
                    _show_operation_error(error)
        else:
            st.info("No numeric columns with missing values.")

        categorical_missing = [
            column for column in dataframe.columns
            if not dataframe[column].dtype.kind in "biufc" and dataframe[column].isna().any()
        ]
        if categorical_missing:
            selected_categorical = st.multiselect("Categorical columns with missing values", categorical_missing)
            fill_value = st.text_input("Custom categorical value (blank uses mode)")
            if st.button("Fill categorical missing values") and selected_categorical:
                try:
                    _set_working_dataframe(
                        selected_key,
                        fill_missing_categorical(dataframe, selected_categorical, fill_value or None),
                    )
                    st.success("Categorical missing values filled in the working copy.")
                except CleaningError as error:
                    _show_operation_error(error)
        else:
            st.info("No categorical columns with missing values.")

        if st.button("Remove duplicate rows"):
            before = len(dataframe)
            _set_working_dataframe(selected_key, remove_duplicate_rows(dataframe))
            st.success(f"Removed {before - len(st.session_state['cleaned_datasets'][selected_key]):,} duplicate rows.")

    with structure_tab:
        removable = st.multiselect("Columns to remove", list(dataframe.columns))
        if st.button("Remove selected columns") and removable:
            try:
                _set_working_dataframe(selected_key, remove_columns(dataframe, removable))
                st.success("Selected columns removed from the working copy.")
            except CleaningError as error:
                _show_operation_error(error)

        rename_source = st.selectbox("Column to rename", list(dataframe.columns))
        rename_target = st.text_input("New column name")
        if st.button("Rename column") and rename_target:
            try:
                _set_working_dataframe(selected_key, rename_column(dataframe, rename_source, rename_target))
                st.success("Column renamed in the working copy.")
            except CleaningError as error:
                _show_operation_error(error)

        convert_column = st.selectbox("Column to convert", list(dataframe.columns))
        target_type = st.selectbox("Target type", ["string", "numeric", "integer", "datetime", "category"])
        if st.button("Convert column type"):
            _set_working_dataframe(selected_key, convert_column_type(dataframe, convert_column, target_type))
            st.success("Column type converted. Invalid values became missing values where applicable.")

    with filter_tab:
        filter_column = st.selectbox("Filter column", list(dataframe.columns))
        filter_operator = st.selectbox(
            "Filter condition",
            ["equals", "not equals", "contains", "greater than", "less than", "is missing", "is not missing"],
        )
        filter_value = st.text_input("Filter value", disabled=filter_operator in {"is missing", "is not missing"})
        if st.button("Apply filter"):
            try:
                _set_working_dataframe(selected_key, filter_rows(dataframe, filter_column, filter_operator, filter_value))
                st.success("Filter applied to the working copy.")
            except CleaningError as error:
                _show_operation_error(error)

    dataframe = st.session_state["cleaned_datasets"][selected_key]
    st.subheader("Working-copy preview")
    st.dataframe(dataframe.head(100), use_container_width=True, hide_index=True)
    csv_buffer = BytesIO()
    dataframe.to_csv(csv_buffer, index=False)
    st.download_button(
        "Download cleaned CSV",
        data=csv_buffer.getvalue(),
        file_name=f"cleaned_{loaded.file_name.rsplit('.', 1)[0]}.csv",
        mime="text/csv",
    )

