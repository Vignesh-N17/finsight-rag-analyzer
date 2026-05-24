"""Key Metrics Extractor page."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils.metrics_extractor import extract_metrics, metrics_to_dataframe, parse_dollar_value
from utils.ui_helpers import apply_custom_css, get_active_document, init_session_state, page_header

apply_custom_css()
init_session_state()
page_header("Key Metrics Extractor", "Auto-extract revenue, profit, EPS, growth, and ratios via pattern matching")

doc_id, doc = get_active_document()

if not doc:
    st.warning("No active document. Upload or load the sample report first.")
    st.stop()

st.caption(f"Analyzing: **{doc['info']['filename']}**")

with st.spinner("Extracting financial metrics..."):
    progress = st.progress(0, text="Scanning document text...")
    full_text = doc["full_text"]
    progress.progress(60, text="Applying regex patterns...")
    metrics = extract_metrics(full_text)
    progress.progress(100, text="Done!")

st.success("Metrics extraction complete")

# Summary cards
c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric("Revenue Matches", len(metrics["revenue"]))
with c2:
    st.metric("Net Income Matches", len(metrics["net_income"]))
with c3:
    st.metric("EPS Matches", len(metrics["eps"]))
with c4:
    st.metric("Growth / Ratios", len(metrics["growth"]) + len(metrics["ratios"]))

st.subheader("Extracted Values")
st.dataframe(metrics_to_dataframe(metrics), use_container_width=True, hide_index=True)

# Chart: parsed revenue vs net income if available
rev_vals = [parse_dollar_value(r) for r in metrics["revenue"] if parse_dollar_value(r)]
inc_vals = [parse_dollar_value(n) for n in metrics["net_income"] if parse_dollar_value(n)]

if rev_vals or inc_vals:
    st.subheader("Financial Highlights Chart")
    labels = []
    values = []
    if rev_vals:
        labels.append("Revenue (B)")
        values.append(rev_vals[0])
    if inc_vals:
        labels.append("Net Income (B)")
        values.append(inc_vals[0])

    fig = go.Figure(
        data=[
            go.Bar(
                x=labels,
                y=values,
                marker_color=["#00ff88", "#3d8bfd"][: len(labels)],
            )
        ]
    )
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0B0E14",
        plot_bgcolor="#151922",
        font_color="#E8EAED",
        title="Key Figures (USD Billions, first match)",
        yaxis_title="Billions USD",
        height=400,
    )
    st.plotly_chart(fig, use_container_width=True)

if metrics["growth"]:
    st.subheader("Growth Mentions")
    fig2 = px.bar(
        pd.DataFrame({"statement": metrics["growth"]}),
        x="statement",
        y=[1] * len(metrics["growth"]),
        title="YoY Growth References Found",
    )
    fig2.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0B0E14",
        plot_bgcolor="#151922",
        showlegend=False,
        height=300,
    )
    fig2.update_yaxes(visible=False)
    st.plotly_chart(fig2, use_container_width=True)

with st.expander("View raw extraction patterns"):
    st.code(
        "Patterns: revenue, net income, EPS, YoY growth %, margins, P/E, debt-to-equity, ROE",
        language="text",
    )
