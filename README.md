# FinSight — AI Financial Document Analyzer

FinSight is a **local-first** Streamlit app for analyzing company annual reports and earnings PDFs using retrieval-augmented generation (RAG). No OpenAI or cloud API keys required.

## Features

- **Document Upload** — PDF drag-and-drop or built-in Apple-style sample report
- **AI Q&A** — Natural language questions with page citations and confidence scores
- **Key Metrics** — Regex extraction of revenue, net income, EPS, growth, ratios
- **Executive Summary** — Section-based summary from indexed chunks
- **Comparison** — Side-by-side metrics and embedding similarity for two documents

## Tech Stack

- Python 3, Streamlit
- [sentence-transformers](https://www.sbert.net/) (`all-MiniLM-L6-v2`)
- ChromaDB, pdfplumber, scikit-learn, plotly, pandas

## Quick Start

```bash
pip install -r requirements.txt
streamlit run app.py --server.port 8504
```

Open http://localhost:8504

1. Go to **Upload** → click **Load Sample Report**
2. Try **AI Q&A**, **Key Metrics**, **Summary**, or **Comparison** (needs two docs)

## Project Structure

```
finsight/
├── app.py
├── pages/
│   ├── upload.py
│   ├── qa.py
│   ├── metrics.py
│   ├── summary.py
│   └── comparison.py
├── utils/
│   ├── pdf_processor.py
│   ├── embedder.py
│   ├── metrics_extractor.py
│   └── ui_helpers.py
├── data/
│   └── sample_report.txt
└── requirements.txt
```

## How RAG Works

1. Extract text per page (`pdfplumber`)
2. Chunk text (500 chars, 50 overlap)
3. Embed with `all-MiniLM-L6-v2`
4. Store in ChromaDB (cosine similarity)
5. On question: retrieve top 5 chunks → extractive answer + page citations

## License

MIT — for educational and demo use.
