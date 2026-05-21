from pathlib import Path

from fastapi.testclient import TestClient

from app.core.config import settings
from app.main import app


def test_health() -> None:
    client = TestClient(app)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_ui_serves_homepage() -> None:
    client = TestClient(app)

    response = client.get("/")

    assert response.status_code == 200
    assert "Citation RAG" in response.text


def test_ingest_and_query_api(tmp_path: Path, monkeypatch, sample_pdf: bytes) -> None:
    monkeypatch.setattr(settings, "data_dir", tmp_path)
    settings.__dict__.pop("index_path", None)
    client = TestClient(app)

    ingest = client.post(
        "/api/v1/documents/ingest",
        files={"file": ("paper.pdf", sample_pdf, "application/pdf")},
    )
    assert ingest.status_code == 201

    query = client.post(
        "/api/v1/query",
        json={"question": "What should citation grounded assistants include?", "top_k": 2},
    )
    assert query.status_code == 200
    assert query.json()["citations"]
