# Citation-Grounded RAG Research Assistant

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![RAG](https://img.shields.io/badge/RAG-Citation%20Grounded-7C3AED?style=for-the-badge)
![CI](https://img.shields.io/badge/GitHub%20Actions-CI%2FCD-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)

> A production-minded FastAPI backend that turns research PDFs into cited, retrieval-grounded answers.

Dockerized FastAPI backend for a research assistant that ingests PDFs, chunks and indexes text, retrieves relevant passages with vector search, generates citation-grounded answers, evaluates retrieval/answer quality, and ships with logging, tests, and CI/CD-ready project structure.

## Features

- PDF ingestion with page-level metadata
- Deterministic local embeddings for repeatable tests and offline demos
- JSON-backed vector store for simple local persistence
- Optional OpenAI answer generation when `OPENAI_API_KEY` is configured
- Citation-grounded fallback answer generation when no LLM key is present
- Retrieval and answer evaluation endpoints
- Structured JSON logging
- Docker and Docker Compose support
- Pytest coverage for ingestion, retrieval, API, and evaluation
- GitHub Actions workflow for linting and tests

## Quick Start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
copy .env.example .env
uvicorn app.main:app --reload
```

API docs are available at `http://127.0.0.1:8000/docs`.

The web UI is available at `http://127.0.0.1:8000/`.

## Docker

```powershell
docker compose up --build
```

## Core Endpoints

- `GET /health` - service and index status
- `POST /api/v1/documents/ingest` - upload one PDF
- `POST /api/v1/documents/ingest/batch` - upload multiple PDFs
- `GET /api/v1/documents` - list indexed documents
- `DELETE /api/v1/documents/{document_id}` - remove a document from the index
- `POST /api/v1/query` - retrieve context and generate a cited answer
- `POST /api/v1/evaluate` - run lightweight quality checks against question/answer pairs

## Example Query

```json
{
  "question": "What does the paper say about retrieval quality?",
  "top_k": 5,
  "min_score": 0.1
}
```

Responses include `answer`, `citations`, retrieved `contexts`, model metadata, and timing.

## Configuration

Copy `.env.example` to `.env`.

| Variable | Default | Purpose |
| --- | --- | --- |
| `APP_NAME` | `Citation RAG Assistant` | API title |
| `DATA_DIR` | `./data` | Persistent local storage |
| `OPENAI_API_KEY` | empty | Enables OpenAI answer generation |
| `OPENAI_MODEL` | `gpt-4.1-mini` | Chat model used when API key is present |
| `LOG_LEVEL` | `INFO` | Application log level |
| `CHUNK_SIZE` | `900` | Approximate chunk size in characters |
| `CHUNK_OVERLAP` | `150` | Chunk overlap in characters |

## Development

```powershell
pytest
ruff check .
```

The project is designed so tests do not require network access or paid APIs.
