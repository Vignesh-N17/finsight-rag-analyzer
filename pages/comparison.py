"""Document Comparison page."""

import plotly.graph_objects as go
import streamlit as st

from utils.embedder import get_embedding_model
from utils.metrics_extractor import compare_documents_metrics, extract_metrics
from utils.ui_helpers import apply_custom_css, init_session_state, list_documents, page_header

apply_custom_css()
init_session_state()
page_header("Comparison", "Compare two uploaded financial documents side by side")

docs = list_documents()

if len(docs) < 1:
    st.warning("Upload at least one document to compare. Load two documents for full comparison.")
    st.stop()

doc_options = {f"{d['info']['filename']} ({did})": did for did, d in docs}

col_a, col_b = st.columns(2)
with col_a:
    key_a = st.selectbox("Document A", options=list(doc_options.keys()), index=0)
with col_b:
    idx_b = 1 if len(doc_options) > 1 else 0
    key_b = st.selectbox("Document B", options=list(doc_options.keys()), index=idx_b)

id_a = doc_options[key_a]
id_b = doc_options[key_b]

if id_a == id_b and len(docs) < 2:
    st.info("Upload a second document to enable comparison.")
    st.stop()

doc_a = st.session_state.documents[id_a]
doc_b = st.session_state.documents[id_b]

if st.button("Run Comparison", type="primary"):
    progress = st.progress(0, text="Extracting metrics from Document A...")
    metrics_a = extract_metrics(doc_a["full_text"])
    progress.progress(40, text="Extracting metrics from Document B...")
    metrics_b = extract_metrics(doc_b["full_text"])
    progress.progress(70, text="Computing semantic similarity...")
    model = get_embedding_model()
    text_a = doc_a["full_text"][:8000]
    text_b = doc_b["full_text"][:8000]
    emb = model.encode([text_a, text_b], show_progress_bar=False)
    from sklearn.metrics.pairwise import cosine_similarity

    sim = float(cosine_similarity([emb[0]], [emb[1]])[0][0])
    progress.progress(100, text="Done!")

    st.session_state["comparison_result"] = {
        "metrics_a": metrics_a,
        "metrics_b": metrics_b,
        "table": compare_documents_metrics(metrics_a, metrics_b),
        "similarity": sim,
        "names": (doc_a["info"]["filename"], doc_b["info"]["filename"]),
    }

result = st.session_state.get("comparison_result")
if result:
    st.metric(
        "Document Semantic Similarity",
        f"{result['similarity']:.1%}",
        help="Cosine similarity of document embeddings (first 8k chars each)",
    )

    st.subheader("Metrics Side-by-Side")
    st.dataframe(result["table"], use_container_width=True, hide_index=True)

    names = result["names"]

    # Word count comparison
    fig2 = go.Figure(
        data=[
            go.Bar(
                x=[names[0], names[1]],
                y=[
                    st.session_state.documents[id_a]["info"]["page_count"],
                    st.session_state.documents[id_b]["info"]["page_count"],
                ],
                marker_color=["#00ff88", "#3d8bfd"],
            )
        ]
    )
    fig2.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0B0E14",
        plot_bgcolor="#151922",
        title="Page Count Comparison",
        yaxis_title="Pages",
        height=350,
    )
    st.plotly_chart(fig2, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"### {names[0]}")
        for cat, label in [
            ("revenue", "Revenue"),
            ("net_income", "Net Income"),
            ("eps", "EPS"),
        ]:
            vals = result["metrics_a"].get(cat, [])
            st.write(f"**{label}:** {vals[0] if vals else 'N/A'}")
    with col2:
        st.markdown(f"### {names[1]}")
        for cat, label in [
            ("revenue", "Revenue"),
            ("net_income", "Net Income"),
            ("eps", "EPS"),
        ]:
            vals = result["metrics_b"].get(cat, [])
            st.write(f"**{label}:** {vals[0] if vals else 'N/A'}")
else:
    st.info("Select two documents and click **Run Comparison**.")
