from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from app.core.config import settings
from app.models.schemas import (
    DocumentListResponse,
    EvaluationRequest,
    EvaluationResponse,
    IngestResponse,
    QueryRequest,
    QueryResponse,
)
from app.services.evaluator import Evaluator
from app.services.ingestion import IngestionService
from app.services.rag import RAGService
from app.storage.vector_store import VectorStore

router = APIRouter(prefix="/api/v1")


def get_vector_store() -> VectorStore:
    return VectorStore(settings.index_path)


def get_ingestion_service(
    store: Annotated[VectorStore, Depends(get_vector_store)],
) -> IngestionService:
    return IngestionService(store)


def get_rag_service(store: Annotated[VectorStore, Depends(get_vector_store)]) -> RAGService:
    return RAGService(store)


@router.post(
    "/documents/ingest",
    response_model=IngestResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["documents"],
)
async def ingest_document(
    ingestion: Annotated[IngestionService, Depends(get_ingestion_service)],
    file: UploadFile = File(...),
) -> IngestResponse:
    if file.content_type not in {"application/pdf", "application/octet-stream"}:
        raise HTTPException(status_code=400, detail="Only PDF uploads are supported.")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    return ingestion.ingest_pdf(content, file.filename or "document.pdf")


@router.post(
    "/documents/ingest/batch",
    response_model=list[IngestResponse],
    status_code=status.HTTP_201_CREATED,
    tags=["documents"],
)
async def ingest_documents(
    ingestion: Annotated[IngestionService, Depends(get_ingestion_service)],
    files: list[UploadFile] = File(...),
) -> list[IngestResponse]:
    responses: list[IngestResponse] = []
    for file in files:
        content = await file.read()
        responses.append(ingestion.ingest_pdf(content, file.filename or "document.pdf"))
    return responses


@router.get("/documents", response_model=DocumentListResponse, tags=["documents"])
def list_documents(store: Annotated[VectorStore, Depends(get_vector_store)]) -> DocumentListResponse:
    return DocumentListResponse(documents=store.list_documents())


@router.delete("/documents/{document_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["documents"])
def delete_document(
    document_id: str,
    store: Annotated[VectorStore, Depends(get_vector_store)],
) -> None:
    if not store.delete_document(document_id):
        raise HTTPException(status_code=404, detail="Document not found.")


@router.post("/query", response_model=QueryResponse, tags=["rag"])
def query(
    request: QueryRequest,
    rag: Annotated[RAGService, Depends(get_rag_service)],
) -> QueryResponse:
    response = rag.answer(request)
    if not response.contexts:
        raise HTTPException(status_code=404, detail="No relevant context found.")
    return response


@router.post("/evaluate", response_model=EvaluationResponse, tags=["evaluation"])
def evaluate(
    request: EvaluationRequest,
    rag: Annotated[RAGService, Depends(get_rag_service)],
) -> EvaluationResponse:
    return Evaluator(rag).evaluate(request)
