"""Document Summary page."""

import streamlit as st

from utils.embedder import generate_executive_summary
from utils.ui_helpers import apply_custom_css, get_active_document, init_session_state, page_header

apply_custom_css()
init_session_state()
page_header("Document Summary", "Auto-generated executive summary from indexed sections")

doc_id, doc = get_active_document()

if not doc:
    st.warning("No active document. Upload or load the sample report first.")
    st.stop()

st.caption(f"Summarizing: **{doc['info']['filename']}**")

max_sections = st.slider("Summary sections", min_value=3, max_value=10, value=6)

if st.button("Generate Executive Summary", type="primary"):
    progress = st.progress(0, text="Selecting representative sections...")
    progress.progress(50, text="Building summary...")
    summary = generate_executive_summary(doc["chunks"], max_sections=max_sections)
    progress.progress(100, text="Complete!")
    st.session_state[f"summary_{doc_id}"] = summary

cached = st.session_state.get(f"summary_{doc_id}")
if cached:
    st.markdown(cached)
    st.download_button(
        "Download Summary (Markdown)",
        data=cached,
        file_name=f"finsight_summary_{doc_id}.md",
        mime="text/markdown",
    )
else:
    st.info("Click **Generate Executive Summary** to create a local summary from your document.")

st.markdown("---")
st.subheader("Document Overview")
info = doc["info"]
col1, col2, col3 = st.columns(3)
col1.metric("Pages", info["page_count"])
col2.metric("Words", f"{info['total_words']:,}")
col3.metric("Chunks Indexed", len(doc["chunks"]))
