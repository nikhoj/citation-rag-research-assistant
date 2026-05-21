from app.models.schemas import EvaluationCase, EvaluationRequest
from app.services.evaluator import Evaluator
from app.services.ingestion import IngestionService
from app.services.rag import RAGService
from app.storage.vector_store import VectorStore


def test_evaluator_scores_cases(vector_store: VectorStore, sample_pdf: bytes) -> None:
    IngestionService(vector_store).ingest_pdf(sample_pdf, "rag.pdf")
    evaluator = Evaluator(RAGService(vector_store))

    response = evaluator.evaluate(
        EvaluationRequest(
            cases=[
                EvaluationCase(
                    question="What does retrieval augmented generation use?",
                    expected_answer="search to ground answers in documents",
                )
            ]
        )
    )

    assert response.results[0].groundedness > 0
    assert response.pass_rate >= 0
