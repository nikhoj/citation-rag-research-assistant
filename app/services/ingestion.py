import hashlib
import io
import logging

from pypdf import PdfReader

from app.core.config import settings
from app.models.schemas import IngestResponse
from app.services.chunking import chunk_text
from app.services.embeddings import embedding_model
from app.storage.vector_store import ChunkRecord, VectorStore

logger = logging.getLogger(__name__)


class IngestionService:
    def __init__(self, store: VectorStore) -> None:
        self.store = store

    def ingest_pdf(self, content: bytes, filename: str) -> IngestResponse:
        document_id = hashlib.sha256(content).hexdigest()[:16]
        reader = PdfReader(io.BytesIO(content))
        records: list[ChunkRecord] = []

        for page_index, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            for chunk_index, chunk in enumerate(
                chunk_text(
                    text,
                    chunk_size=settings.chunk_size,
                    overlap=settings.chunk_overlap,
                ),
                start=1,
            ):
                chunk_id = f"{document_id}:p{page_index}:c{chunk_index}"
                records.append(
                    ChunkRecord(
                        chunk_id=chunk_id,
                        document_id=document_id,
                        filename=filename,
                        page=page_index,
                        text=chunk,
                        embedding=embedding_model.embed(chunk),
                    )
                )

        self.store.upsert_document(
            document_id=document_id,
            filename=filename,
            pages=len(reader.pages),
            chunks=records,
        )
        logger.info("indexed_pdf document_id=%s filename=%s chunks=%s", document_id, filename, len(records))
        return IngestResponse(
            document_id=document_id,
            filename=filename,
            pages=len(reader.pages),
            chunks_indexed=len(records),
        )
