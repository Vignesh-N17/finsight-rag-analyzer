"""Streamlit-cached wrappers around rag_engine."""

from __future__ import annotations

from typing import Any

import streamlit as st

from utils import rag_engine

MODEL_NAME = rag_engine.MODEL_NAME
TOP_K = rag_engine.TOP_K


@st.cache_resource(show_spinner="Loading embedding model (first run may take a minute)...")
def get_embedding_model():
    return rag_engine.get_embedding_model()


@st.cache_resource(show_spinner=False)
def get_chroma_client():
    return rag_engine.get_chroma_client()


def index_document(doc_id: str, chunks: list[dict[str, Any]]) -> dict[str, Any]:
    get_embedding_model()
    get_chroma_client()
    return rag_engine.index_document(doc_id, chunks)


def query_document(
    doc_id: str,
    question: str,
    top_k: int = TOP_K,
    collection_name: str | None = None,
    chunks: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    get_embedding_model()
    return rag_engine.query_document(
        doc_id, question, top_k=top_k, collection_name=collection_name, chunks=chunks
    )


def generate_executive_summary(chunks: list[dict[str, Any]], max_sections: int = 6) -> str:
    return rag_engine.generate_executive_summary(chunks, max_sections=max_sections)
