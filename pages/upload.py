"""Document Upload page."""

from __future__ import annotations

import uuid
from pathlib import Path

import streamlit as st

from utils.embedder import index_document
from utils.pdf_processor import (
    chunk_pages,
    extract_pages_from_pdf,
    get_document_info,
    load_text_as_pages,
)
from utils.ui_helpers import apply_custom_css, init_session_state, page_header

apply_custom_css()
init_session_state()
page_header("Document Upload", "Upload a PDF or load the built-in sample annual report")


def _process_and_store(doc_id: str, filename: str, pages: list) -> None:
    progress = st.progress(0, text="Chunking document...")
    chunks = chunk_pages(pages)
    progress.progress(40, text="Generating embeddings (local model)...")
    index_meta = index_document(doc_id, chunks)
    progress.progress(100, text="Indexing complete!")

    info = get_document_info(pages, filename)
    st.session_state.documents[doc_id] = {
        "filename": filename,
        "pages": pages,
        "chunks": chunks,
        "info": info,
        "index_meta": index_meta,
        "full_text": "\n\n".join(p["text"] for p in pages),
    }
    st.session_state.active_doc_id = doc_id


col_upload, col_sample = st.columns([2, 1])

with col_upload:
    uploaded = st.file_uploader(
        "Drag and drop your annual report or earnings PDF",
        type=["pdf"],
        help="Text-based PDFs work best. Scanned images may not extract text.",
    )

    if uploaded is not None:
        if st.button("Process PDF", type="primary", use_container_width=True):
            try:
                with st.spinner("Extracting text from PDF..."):
                    file_bytes = uploaded.read()
                    pages = extract_pages_from_pdf(file_bytes)
                doc_id = str(uuid.uuid4())[:8]
                _process_and_store(doc_id, uploaded.name, pages)
                st.success(f"Indexed **{uploaded.name}** ({len(pages)} pages, {len(st.session_state.documents[doc_id]['chunks'])} chunks)")
            except Exception as exc:
                st.error(f"Processing failed: {exc}")

with col_sample:
    st.markdown("### Quick Demo")
    st.caption("No PDF handy? Load Apple-style sample data instantly.")
    if st.button("Load Sample Report", use_container_width=True):
        try:
            sample_path = Path(__file__).resolve().parent.parent / "data" / "sample_report.txt"
            pages = load_text_as_pages(sample_path)
            doc_id = "sample_apple"
            _process_and_store(doc_id, "sample_report.txt (Apple-style 10-K)", pages)
            st.success("Sample report loaded and indexed!")
        except Exception as exc:
            st.error(f"Failed to load sample: {exc}")

st.markdown("---")

if st.session_state.documents:
    st.subheader("Loaded Documents")
    for doc_id, doc in st.session_state.documents.items():
        info = doc["info"]
        is_active = st.session_state.active_doc_id == doc_id
        label = f"{'🟢 ' if is_active else ''}{info['filename']} — {info['page_count']} pages"

        c1, c2 = st.columns([4, 1])
        with c1:
            with st.expander(label, expanded=is_active):
                st.write(f"**Words:** {info['total_words']:,} · **Chunks:** {len(doc['chunks'])}")
                st.write(f"**Avg words/page:** {info['avg_words_per_page']}")
                if doc.get("index_meta"):
                    st.write(f"**Embeddings:** {doc['index_meta']['chunk_count']} vectors")
        with c2:
            if st.button("Set Active", key=f"active_{doc_id}"):
                st.session_state.active_doc_id = doc_id
                st.rerun()
else:
    st.warning("No documents loaded yet. Upload a PDF or load the sample report.")
