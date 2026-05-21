import time

from app.models.schemas import Citation, QueryRequest, QueryResponse, RetrievedContext
from app.services.embeddings import embedding_model
from app.services.llm import AnswerGenerator
from app.storage.vector_store import VectorStore


class RAGService:
    def __init__(self, store: VectorStore) -> None:
        self.store = store
        self.generator = AnswerGenerator()

    def retrieve(self, question: str, *, top_k: int, min_score: float = 0.0) -> list[RetrievedContext]:
        embedding = embedding_model.embed(question)
        results = self.store.search(embedding, top_k=top_k, min_score=min_score)
        return [
            RetrievedContext(
                document_id=result.record.document_id,
                filename=result.record.filename,
                page=result.record.page,
                chunk_id=result.record.chunk_id,
                score=result.score,
                quote=result.record.text[:240],
                text=result.record.text,
            )
            for result in results
        ]

    def answer(self, request: QueryRequest) -> QueryResponse:
        started = time.perf_counter()
        contexts = self.retrieve(
            request.question,
            top_k=request.top_k,
            min_score=request.min_score,
        )
        answer = self.generator.generate(request.question, contexts)
        citations = [
            Citation(
                document_id=context.document_id,
                filename=context.filename,
                page=context.page,
                chunk_id=context.chunk_id,
                score=context.score,
                quote=context.quote,
            )
            for context in contexts
        ]
        return QueryResponse(
            answer=answer,
            citations=citations,
            contexts=contexts,
            model=self.generator.model_name,
            latency_ms=int((time.perf_counter() - started) * 1000),
        )
