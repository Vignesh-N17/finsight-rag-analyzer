"""Shared Streamlit UI helpers for FinSight."""

from __future__ import annotations

import streamlit as st


ACCENT = "#00ff88"
BG = "#0B0E14"


def init_session_state() -> None:
    if "documents" not in st.session_state:
        st.session_state.documents = {}
    if "active_doc_id" not in st.session_state:
        st.session_state.active_doc_id = None
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []


def apply_custom_css() -> None:
    st.markdown(
        f"""
        <style>
        .stApp {{ background-color: {BG}; }}
        h1, h2, h3 {{ color: {ACCENT} !important; }}
        .finsight-header {{
            font-size: 2rem;
            font-weight: 700;
            color: {ACCENT};
            margin-bottom: 0.25rem;
        }}
        .finsight-sub {{
            color: #9aa0a6;
            margin-bottom: 1.5rem;
        }}
        .metric-card {{
            background: #151922;
            border: 1px solid #1e2430;
            border-radius: 8px;
            padding: 1rem;
            border-left: 4px solid {ACCENT};
        }}
        .chat-user {{
            background: #1a2332;
            border-radius: 12px 12px 4px 12px;
            padding: 12px 16px;
            margin: 8px 0;
            border-left: 3px solid #3d5a80;
        }}
        .chat-assistant {{
            background: #0f1a14;
            border-radius: 12px 12px 12px 4px;
            padding: 12px 16px;
            margin: 8px 0;
            border-left: 3px solid {ACCENT};
        }}
        .source-tag {{
            display: inline-block;
            background: #1e2a22;
            color: {ACCENT};
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 0.85rem;
            margin-right: 6px;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def page_header(title: str, subtitle: str = "") -> None:
    st.markdown(f'<p class="finsight-header">{title}</p>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<p class="finsight-sub">{subtitle}</p>', unsafe_allow_html=True)


def get_active_document():
    init_session_state()
    doc_id = st.session_state.active_doc_id
    if doc_id and doc_id in st.session_state.documents:
        return doc_id, st.session_state.documents[doc_id]
    return None, None


def list_documents() -> list[tuple[str, dict]]:
    init_session_state()
    return list(st.session_state.documents.items())
