import io
from pathlib import Path

import pytest
from reportlab.pdfgen import canvas

from app.storage.vector_store import VectorStore


@pytest.fixture()
def vector_store(tmp_path: Path) -> VectorStore:
    return VectorStore(tmp_path / "index.json")


@pytest.fixture()
def sample_pdf() -> bytes:
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer)
    pdf.drawString(72, 720, "Retrieval augmented generation uses search to ground answers in documents.")
    pdf.drawString(72, 700, "Citation grounded assistants should quote pages and source filenames.")
    pdf.showPage()
    pdf.save()
    return buffer.getvalue()
