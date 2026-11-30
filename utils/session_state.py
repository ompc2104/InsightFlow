"""Small helpers for consistent Streamlit session-state initialization."""

from __future__ import annotations

from datetime import datetime

import streamlit as st


def initialize_session_state() -> None:
    """Initialize application collections once per Streamlit session."""
    defaults = {
        "datasets": {},
        "cleaned_datasets": {},
        "anomaly_results": {},
        "analyst_history": {},
        "activity_log": [],
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def record_activity(message: str) -> None:
    """Add a bounded, local activity entry to the current session."""
    activity_log = st.session_state.setdefault("activity_log", [])
    activity_log.insert(
        0,
        {
            "timestamp": datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S"),
            "message": message,
        },
    )
    del activity_log[20:]
