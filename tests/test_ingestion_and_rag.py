from app.models.schemas import QueryRequest
from app.services.ingestion import IngestionService
from app.services.rag import RAGService
from app.storage.vector_store import VectorStore


def test_ingest_pdf_indexes_chunks(vector_store: VectorStore, sample_pdf: bytes) -> None:
    response = IngestionService(vector_store).ingest_pdf(sample_pdf, "rag.pdf")

    assert response.filename == "rag.pdf"
    assert response.pages == 1
    assert response.chunks_indexed >= 1
    assert vector_store.list_documents()[0].chunks == response.chunks_indexed


def test_rag_returns_cited_answer(vector_store: VectorStore, sample_pdf: bytes) -> None:
    IngestionService(vector_store).ingest_pdf(sample_pdf, "rag.pdf")

    response = RAGService(vector_store).answer(
        QueryRequest(question="How does RAG ground answers?", top_k=2)
    )

    assert "rag.pdf" in response.answer
    assert response.citations
    assert response.contexts[0].page == 1
