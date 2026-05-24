"""PDF and text extraction with chunking for RAG."""

from __future__ import annotations

import io
import re
from pathlib import Path
from typing import Any

import pdfplumber


CHUNK_SIZE = 500
CHUNK_OVERLAP = 50


def extract_pages_from_pdf(file_bytes: bytes) -> list[dict[str, Any]]:
    """Extract text page by page from a PDF using pdfplumber."""
    pages: list[dict[str, Any]] = []
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for i, page in enumerate(pdf.pages, start=1):
                text = page.extract_text() or ""
                pages.append({"page_num": i, "text": text.strip()})
    except Exception as exc:
        raise ValueError(f"Failed to read PDF: {exc}") from exc
    if not any(p["text"] for p in pages):
        raise ValueError("No extractable text found in this PDF.")
    return pages


def load_text_as_pages(file_path: str | Path, chars_per_page: int = 3000) -> list[dict[str, Any]]:
    """Load a plain text file and split into pseudo-pages for citation."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Sample file not found: {path}")
    content = path.read_text(encoding="utf-8")
    if not content.strip():
        raise ValueError("Sample report file is empty.")

    pages: list[dict[str, Any]] = []
    paragraphs = re.split(r"\n\s*\n", content.strip())
    current = ""
    page_num = 1

    for para in paragraphs:
        if len(current) + len(para) + 2 > chars_per_page and current:
            pages.append({"page_num": page_num, "text": current.strip()})
            page_num += 1
            current = para
        else:
            current = f"{current}\n\n{para}".strip() if current else para

    if current.strip():
        pages.append({"page_num": page_num, "text": current.strip()})

    return pages


def chunk_pages(
    pages: list[dict[str, Any]],
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP,
) -> list[dict[str, Any]]:
    """Split page text into overlapping chunks with page metadata."""
    chunks: list[dict[str, Any]] = []
    chunk_id = 0

    for page in pages:
        text = page["text"]
        page_num = page["page_num"]
        if not text:
            continue

        start = 0
        while start < len(text):
            end = start + chunk_size
            chunk_text = text[start:end].strip()
            if chunk_text:
                chunks.append(
                    {
                        "id": f"chunk_{chunk_id}",
                        "text": chunk_text,
                        "page_num": page_num,
                        "char_start": start,
                    }
                )
                chunk_id += 1
            if end >= len(text):
                break
            start = max(start + 1, end - overlap)

    if not chunks:
        raise ValueError("Document produced no text chunks for indexing.")
    return chunks


def get_document_info(pages: list[dict[str, Any]], filename: str) -> dict[str, Any]:
    """Build summary metadata for a processed document."""
    total_chars = sum(len(p["text"]) for p in pages)
    total_words = sum(len(p["text"].split()) for p in pages)
    return {
        "filename": filename,
        "page_count": len(pages),
        "total_characters": total_chars,
        "total_words": total_words,
        "avg_words_per_page": round(total_words / max(len(pages), 1), 1),
    }
