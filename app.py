"""FinSight - AI Financial Document Analyzer (main entry)."""

from pathlib import Path

import streamlit as st

from utils.ui_helpers import apply_custom_css, init_session_state, page_header

st.set_page_config(
    page_title="FinSight | AI Financial Document Analyzer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_session_state()
apply_custom_css()

page_header(
    "FinSight",
    "AI Financial Document Analyzer — local RAG, zero API keys",
)

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Documents Loaded", len(st.session_state.documents))
with col2:
    active = st.session_state.active_doc_id
    st.metric("Active Document", active[:20] + "…" if active and len(active) > 20 else active or "None")
with col3:
    st.metric("Embedding Model", "all-MiniLM-L6-v2")

st.markdown("---")

st.markdown(
    """
    ### Welcome

    **FinSight** helps you analyze annual reports and earnings documents using
  retrieval-augmented generation — entirely on your machine.

    | Feature | Description |
    |---------|-------------|
    | **Document Upload** | Drag & drop PDFs or load the built-in sample report |
    | **AI Q&A** | Ask questions in natural language with page citations |
    | **Key Metrics** | Auto-extract revenue, profit, EPS, growth, ratios |
    | **Summary** | Executive summary from indexed content |
    | **Comparison** | Side-by-side metrics for two documents |

    Use the sidebar to navigate. Start on **Upload** or load the sample report for an instant demo.
    """
)

sample_path = Path(__file__).parent / "data" / "sample_report.txt"
if sample_path.exists():
    st.info(f"Sample data available at `{sample_path.name}` — load it from the Upload page.")

st.markdown(
    f'<p style="color:#6b7280;font-size:0.85rem;">FinSight v1.0 · Local embeddings · ChromaDB · No API keys required</p>',
    unsafe_allow_html=True,
)
