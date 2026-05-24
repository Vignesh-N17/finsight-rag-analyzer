"""Core RAG logic (no Streamlit dependency)."""

from __future__ import annotations

import re
from functools import lru_cache
from typing import Any

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

MODEL_NAME = "all-MiniLM-L6-v2"
TOP_K = 5


@lru_cache(maxsize=1)
def _load_embedding_model():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(MODEL_NAME)


@lru_cache(maxsize=1)
def _load_chroma_client():
    import chromadb

    return chromadb.Client()


def get_embedding_model():
    return _load_embedding_model()


def get_chroma_client():
    return _load_chroma_client()


def _collection_name(doc_id: str) -> str:
    safe = re.sub(r"[^a-zA-Z0-9_-]", "_", doc_id)[:60]
    return f"finsight_{safe}"


def index_document(doc_id: str, chunks: list[dict[str, Any]]) -> dict[str, Any]:
    model = get_embedding_model()
    client = get_chroma_client()
    name = _collection_name(doc_id)

    try:
        client.delete_collection(name)
    except Exception:
        pass

    collection = client.create_collection(name=name, metadata={"hnsw:space": "cosine"})
    texts = [c["text"] for c in chunks]
    ids = [c["id"] for c in chunks]
    metadatas = [
        {"page_num": int(c["page_num"]), "char_start": int(c.get("char_start", 0))}
        for c in chunks
    ]

    embeddings = model.encode(texts, show_progress_bar=False, convert_to_numpy=True)
    collection.add(
        ids=ids,
        documents=texts,
        embeddings=embeddings.tolist(),
        metadatas=metadatas,
    )

    return {
        "collection_name": name,
        "chunk_count": len(chunks),
        "embedding_dim": int(embeddings.shape[1]),
    }


def query_document(
    doc_id: str,
    question: str,
    top_k: int = TOP_K,
    collection_name: str | None = None,
    chunks: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    model = get_embedding_model()
    q_emb = model.encode([question], convert_to_numpy=True)
    results: list[dict[str, Any]] = []

    if collection_name:
        try:
            client = get_chroma_client()
            collection = client.get_collection(collection_name)
            res = collection.query(
                query_embeddings=q_emb.tolist(),
                n_results=min(top_k, collection.count()),
                include=["documents", "metadatas", "distances"],
            )
            if res["documents"] and res["documents"][0]:
                for doc, meta, dist in zip(
                    res["documents"][0],
                    res["metadatas"][0],
                    res["distances"][0],
                ):
                    similarity = max(0.0, 1.0 - float(dist))
                    results.append(
                        {
                            "text": doc,
                            "page_num": meta.get("page_num", "?"),
                            "similarity": similarity,
                        }
                    )
        except Exception:
            results = []

    if not results and chunks:
        texts = [c["text"] for c in chunks]
        emb = model.encode(texts, show_progress_bar=False, convert_to_numpy=True)
        sims = cosine_similarity(q_emb, emb)[0]
        top_idx = np.argsort(sims)[::-1][:top_k]
        for idx in top_idx:
            results.append(
                {
                    "text": chunks[idx]["text"],
                    "page_num": chunks[idx]["page_num"],
                    "similarity": float(sims[idx]),
                }
            )

    if not results:
        return {
            "answer": "I could not find relevant information in the document for that question.",
            "sources": [],
            "confidence": 0.0,
        }

    answer = _synthesize_answer(question, results)
    confidence = float(np.mean([r["similarity"] for r in results]))
    sources = [
        {"page_num": r["page_num"], "excerpt": r["text"][:280], "similarity": r["similarity"]}
        for r in results
    ]
    return {"answer": answer, "sources": sources, "confidence": confidence}


def _synthesize_answer(question: str, results: list[dict[str, Any]]) -> str:
    best = results[0]["text"]
    q_lower = question.lower()
    keywords = [w for w in re.findall(r"[a-z]{4,}", q_lower) if w not in _STOPWORDS]
    sentences = re.split(r"(?<=[.!?])\s+", best)
    matched = [s for s in sentences if any(k in s.lower() for k in keywords)] if keywords else []
    primary = " ".join(matched[:3]) if matched else best
    if len(primary) > 600:
        primary = primary[:597] + "..."
    supporting_pages = sorted({r["page_num"] for r in results[:3]})
    page_note = ", ".join(str(p) for p in supporting_pages)
    return (
        f"{primary}\n\n"
        f"*(Based on the most relevant passages — see pages {page_note} in the source citations below.)*"
    )


_STOPWORDS = {
    "what", "when", "where", "which", "who", "whom", "whose", "why", "how",
    "does", "did", "have", "has", "had", "been", "being", "were", "was",
    "are", "is", "the", "and", "for", "with", "from", "about", "this",
    "that", "these", "those", "into", "your", "their", "there", "would",
    "could", "should", "company", "report", "annual",
}


def generate_executive_summary(chunks: list[dict[str, Any]], max_sections: int = 6) -> str:
    if not chunks:
        return "No content available to summarize."

    step = max(1, len(chunks) // max_sections)
    selected = [chunks[i] for i in range(0, len(chunks), step)][:max_sections]
    parts = []
    for i, c in enumerate(selected, 1):
        text = c["text"]
        if len(text) > 400:
            text = text[:397] + "..."
        parts.append(f"**Section {i} (Page {c['page_num']})**\n{text}")

    intro = (
        "## Executive Summary\n\n"
        "This summary was generated locally from key sections of the document "
        "using semantic chunk selection (no external API).\n\n"
    )
    return intro + "\n\n".join(parts)
