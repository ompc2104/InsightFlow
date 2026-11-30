"""Reusable presentation helpers for the InsightFlow Streamlit UI."""

from __future__ import annotations

from html import escape

import plotly.graph_objects as go
import streamlit as st


def apply_ui_theme() -> None:
    """Apply InsightFlow's shared premium dark analytics workspace theme."""
    st.markdown(
        """
        <style>
        :root {
            color-scheme: dark;
            --if-bg: #080d18;
            --if-bg-soft: #0c1424;
            --if-panel: #101b2d;
            --if-panel-raised: #14223a;
            --if-border: rgba(148, 163, 184, .14);
            --if-border-strong: rgba(96, 165, 250, .30);
            --if-text: #f1f5ff;
            --if-muted: #91a1bb;
            --if-blue: #4f8cff;
            --if-violet: #9672ff;
            --if-green: #36d6a0;
        }

        html, body, [data-testid="stAppViewContainer"] {
            background: var(--if-bg);
            color: var(--if-text);
        }
        [data-testid="stHeader"] { background: rgba(8, 13, 24, .82); }
        [data-testid="stToolbar"] { right: 1rem; }
        .block-container {
            max-width: 1500px;
            padding: 2.15rem clamp(1rem, 3vw, 3rem) 4rem;
        }
        h1, h2, h3, h4 {
            color: var(--if-text) !important;
            letter-spacing: -.035em;
            font-weight: 680 !important;
        }
        h1 { font-size: clamp(1.9rem, 3vw, 2.45rem) !important; line-height: 1.15 !important; }
        h2 { font-size: 1.38rem !important; margin-top: 1.6rem !important; }
        h3 { font-size: 1.08rem !important; }
        p, label, [data-testid="stMarkdownContainer"] { color: #c2cde0; }
        [data-testid="stCaptionContainer"] { color: var(--if-muted); }

        /* Sidebar / product identity */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0c1629 0%, #0a1120 100%);
            border-right: 1px solid var(--if-border);
        }
        [data-testid="stSidebar"] > div:first-child { padding-top: 1.35rem; }
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
        [data-testid="stSidebar"] label { color: #c6d2e7; }
        [data-testid="stSidebar"] [data-testid="stRadio"] > label {
            color: #7185a5 !important;
            font-size: .70rem !important;
            font-weight: 750 !important;
            letter-spacing: .13em;
            text-transform: uppercase;
        }
        [data-testid="stSidebar"] [role="radiogroup"] { gap: .22rem; }
        [data-testid="stSidebar"] [role="radiogroup"] label {
            border: 1px solid transparent;
            border-radius: .72rem;
            padding: .48rem .62rem;
            transition: background .15s ease, border-color .15s ease;
        }
        [data-testid="stSidebar"] [role="radiogroup"] label:hover {
            background: rgba(79, 140, 255, .09);
            border-color: var(--if-border);
        }
        [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
            background: linear-gradient(100deg, rgba(59, 130, 246, .20), rgba(150, 114, 255, .10));
            border-color: rgba(96, 165, 250, .28);
        }
        .if-brand { padding: .35rem .45rem 1rem; }
        .if-brand-mark {
            display: inline-flex; align-items: center; justify-content: center;
            width: 2.45rem; height: 2.45rem; margin-right: .65rem;
            border-radius: .85rem; color: white; font-size: 1.2rem;
            background: linear-gradient(140deg, var(--if-blue), var(--if-violet));
            box-shadow: 0 9px 26px rgba(79, 140, 255, .28);
        }
        .if-brand-name { color: #fff; font-size: 1.2rem; font-weight: 780; vertical-align: .43rem; letter-spacing: -.04em; }
        .if-sidebar-caption { color: #7486a4; font-size: .78rem; padding-left: .25rem; margin-top: -.6rem; }

        /* Page headers and cards */
        .if-page-kicker {
            color: #83aaff; font-size: .72rem; font-weight: 780;
            letter-spacing: .16em; text-transform: uppercase; margin-bottom: .55rem;
        }
        .if-page-subtitle { color: var(--if-muted); font-size: .96rem; line-height: 1.55; margin-top: -.45rem; margin-bottom: 1.35rem; }
        .if-upload-hero {
            padding: 1.55rem 1.7rem; margin: .45rem 0 1.1rem; border-radius: 1.1rem;
            border: 1px dashed rgba(96, 165, 250, .48);
            background: radial-gradient(ellipse at 90% 0%, rgba(150,114,255,.18), transparent 42%), linear-gradient(120deg, #111e34, #10182a);
        }
        .if-upload-title { color: white; font-size: 1.08rem; font-weight: 730; }
        .if-upload-copy { color: var(--if-muted); margin-top: .35rem; }
        .stMetric {
            background: linear-gradient(145deg, rgba(21, 34, 57, .98), rgba(14, 24, 42, .98));
            border: 1px solid var(--if-border); border-radius: 1rem;
            padding: 1rem 1.05rem; min-height: 6.9rem;
            box-shadow: 0 12px 32px rgba(0,0,0,.13);
        }
        [data-testid="stMetricLabel"] { color: var(--if-muted) !important; font-size: .82rem !important; }
        [data-testid="stMetricValue"] { color: #f7f9ff !important; font-size: clamp(1.25rem, 2vw, 1.7rem) !important; font-weight: 720 !important; }
        [data-testid="stMetricDelta"] { font-size: .76rem !important; }
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background: linear-gradient(145deg, rgba(17, 29, 49, .82), rgba(13, 23, 40, .82));
            border-color: var(--if-border) !important; border-radius: 1rem;
        }
        [data-testid="stDataFrame"], [data-testid="stTable"] {
            border: 1px solid var(--if-border); border-radius: .85rem; overflow: hidden;
        }

        /* Inputs, tabs, buttons and feedback */
        .stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] button {
            min-height: 2.55rem; border: 1px solid rgba(96,165,250,.34);
            border-radius: .72rem; color: #f6f8ff;
            background: linear-gradient(115deg, #2869d8, #6545c8);
            font-weight: 650; transition: transform .16s ease, box-shadow .16s ease, filter .16s ease;
        }
        .stButton > button:hover, .stDownloadButton > button:hover,
        [data-testid="stFormSubmitButton"] button:hover {
            transform: translateY(-1px); filter: brightness(1.08);
            box-shadow: 0 9px 24px rgba(59,130,246,.22); border-color: rgba(147,197,253,.72);
        }
        div[data-baseweb="input"] > div, div[data-baseweb="select"] > div,
        div[data-baseweb="textarea"] > div {
            background: #101b2d; border-color: var(--if-border);
            border-radius: .68rem; color: var(--if-text);
        }
        [data-testid="stFileUploader"] {
            background: rgba(16, 27, 45, .72); border: 1px solid var(--if-border);
            border-radius: .9rem; padding: .75rem;
        }
        [data-testid="stTabs"] button { color: var(--if-muted); font-weight: 600; }
        [data-testid="stTabs"] button[aria-selected="true"] { color: #9bbcff; }
        [data-testid="stChatMessage"] {
            background: rgba(17, 29, 49, .76); border: 1px solid var(--if-border);
            border-radius: 1rem; margin-bottom: .65rem;
        }
        .if-suggestion {
            display: inline-block; padding: .48rem .76rem; margin: .25rem .3rem .35rem 0;
            border: 1px solid var(--if-border); border-radius: 999px;
            color: #c3d4f2; background: #111d31; font-size: .81rem;
        }
        [data-testid="stAlert"] { border-radius: .85rem; }
        hr { border-color: var(--if-border); }
        a { color: #8eb5ff !important; }

        @media (max-width: 900px) {
            .block-container { padding: 1.4rem 1rem 3rem; }
            [data-testid="stSidebar"] { min-width: 0; }
        }
        @media (prefers-reduced-motion: reduce) {
            *, *::before, *::after { transition-duration: .01ms !important; animation-duration: .01ms !important; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def page_header(kicker: str, title: str, subtitle: str) -> None:
    """Render a consistent page heading with an accessible hierarchy."""
    st.markdown(f'<div class="if-page-kicker">{escape(kicker)}</div>', unsafe_allow_html=True)
    st.title(title)
    st.markdown(f'<div class="if-page-subtitle">{escape(subtitle)}</div>', unsafe_allow_html=True)


def style_figure(figure: go.Figure) -> go.Figure:
    """Apply the shared dark Plotly presentation without changing chart data."""
    figure.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#111a2d",
        font={"color": "#dbe7fb", "family": "Inter, Segoe UI, sans-serif"},
        title={"font": {"size": 16, "color": "#f4f8ff"}},
        margin={"l": 18, "r": 18, "t": 54, "b": 18},
        legend={"bgcolor": "rgba(0,0,0,0)"},
        hoverlabel={"bgcolor": "#16213a", "font": {"color": "#f8fbff"}},
    )
    figure.update_xaxes(gridcolor="rgba(148,163,184,.12)", zerolinecolor="rgba(148,163,184,.18)")
    figure.update_yaxes(gridcolor="rgba(148,163,184,.12)", zerolinecolor="rgba(148,163,184,.18)")
    return figure


def dataset_label(key: str) -> str:
    """Format an internal dataset key for human-readable controls."""
    return key.replace("::", " — ").rstrip(" —")


def empty_state(message: str, detail: str) -> None:
    """Render a consistent empty-state panel."""
    with st.container(border=True):
        st.subheader(message)
        st.caption(detail)
