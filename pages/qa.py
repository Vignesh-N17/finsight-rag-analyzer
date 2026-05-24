"""AI Q&A chat page with cited answers."""

import streamlit as st

from utils.embedder import query_document
from utils.ui_helpers import ACCENT, apply_custom_css, get_active_document, init_session_state, page_header

apply_custom_css()
init_session_state()
page_header("AI Q&A", "Ask questions about your document — answers include page citations")

doc_id, doc = get_active_document()

if not doc:
    st.warning("No active document. Go to **Upload** and process a PDF or load the sample report.")
    st.stop()

st.caption(f"Active: **{doc['info']['filename']}** · {doc['info']['page_count']} pages")

# Suggested questions
suggestions = [
    "What was total net sales/revenue?",
    "What is the net income and EPS?",
    "What are the main risk factors?",
    "How did Services perform year over year?",
    "What was cash flow from operations?",
]

st.markdown("**Suggested questions:**")
sug_cols = st.columns(len(suggestions))
suggested_q = None
for i, q in enumerate(suggestions):
    if sug_cols[i].button(q[:28] + "…" if len(q) > 28 else q, key=f"sug_{i}"):
        suggested_q = q

st.markdown("---")

# Chat history display
for turn in st.session_state.chat_history:
    if turn.get("doc_id") != doc_id:
        continue
    st.markdown(
        f'<div class="chat-user"><strong>You:</strong> {turn["question"]}</div>',
        unsafe_allow_html=True,
    )
    conf_color = ACCENT if turn["confidence"] > 0.5 else "#fbbf24"
    st.markdown(
        f'<div class="chat-assistant"><strong>FinSight:</strong> {turn["answer"]}<br>'
        f'<span style="color:{conf_color};font-size:0.9rem;">Confidence: {turn["confidence"]:.0%}</span></div>',
        unsafe_allow_html=True,
    )
    for src in turn.get("sources", []):
        st.markdown(
            f'<span class="source-tag">Page {src["page_num"]}</span> '
            f'<span style="color:#9aa0a6;font-size:0.85rem;">{src["excerpt"][:200]}…</span>',
            unsafe_allow_html=True,
        )

question = st.chat_input("Ask a question about this financial report...")
if suggested_q:
    question = suggested_q

if question:
    with st.spinner("Searching document..."):
        result = query_document(
            doc_id,
            question,
            collection_name=doc.get("index_meta", {}).get("collection_name"),
            chunks=doc["chunks"],
        )

    st.session_state.chat_history.append(
        {
            "doc_id": doc_id,
            "question": question,
            "answer": result["answer"],
            "sources": result["sources"],
            "confidence": result["confidence"],
        }
    )
    st.rerun()

if st.button("Clear chat history"):
    st.session_state.chat_history = []
    st.rerun()
