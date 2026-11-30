"""Ollama-powered natural-language dataset analyst page."""

from __future__ import annotations

import streamlit as st

from config.settings import settings
from services.ai_analyst_service import ask_analyst
from services.ollama_service import OllamaError, OllamaService
from utils.ui import dataset_label, empty_state, page_header


def render_ai_analyst_page() -> None:
    """Render a local-only, context-bounded analyst conversation."""
    page_header(
        "Ask your data",
        "AI Data Analyst",
        "A local, context-bounded analyst for concise explanations of calculated dataset facts.",
    )
    datasets = st.session_state.get("datasets", {})
    if not datasets:
        empty_state("Your analyst is waiting", "Upload a dataset to start a private, local analysis conversation.")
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
    ollama = OllamaService(
        base_url=settings.ollama_base_url,
        model=settings.ollama_model,
        timeout_seconds=settings.ollama_timeout_seconds,
    )
    st.caption(f"Model: `{settings.ollama_model}` · Endpoint: `{settings.ollama_base_url}`")
    st.markdown(
        '<div class="if-suggestion">What stands out in this dataset?</div>'
        '<div class="if-suggestion">Which columns need data-quality attention?</div>'
        '<div class="if-suggestion">Summarize the strongest numeric patterns.</div>',
        unsafe_allow_html=True,
    )

    history = st.session_state.setdefault("analyst_history", {}).setdefault(selected_key, [])
    for message in history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    question = st.chat_input("Ask a question about this dataset")
    if question:
        history.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)
        with st.chat_message("assistant"):
            with st.spinner("Analyzing calculated dataset context..."):
                try:
                    response = ask_analyst(datasets[selected_key].dataframe, question, ollama)
                    st.markdown(response.answer)
                    history.append({"role": "assistant", "content": response.answer})
                except (OllamaError, ValueError) as error:
                    message = f"The analyst could not answer: {error}"
                    st.error(message)
                    history.append({"role": "assistant", "content": message})

