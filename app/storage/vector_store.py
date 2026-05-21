import json
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np

from app.models.schemas import DocumentSummary


@dataclass
class ChunkRecord:
    chunk_id: str
    document_id: str
    filename: str
    page: int
    text: str
    embedding: list[float]


@dataclass
class SearchResult:
    record: ChunkRecord
    score: float


class VectorStore:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self._write({"documents": {}, "chunks": []})

    def upsert_document(
        self,
        *,
        document_id: str,
        filename: str,
        pages: int,
        chunks: list[ChunkRecord],
    ) -> None:
        data = self._read()
        data["chunks"] = [
            chunk for chunk in data["chunks"] if chunk["document_id"] != document_id
        ]
        data["chunks"].extend(asdict(chunk) for chunk in chunks)
        data["documents"][document_id] = {
            "document_id": document_id,
            "filename": filename,
            "pages": pages,
            "chunks": len(chunks),
        }
        self._write(data)

    def list_documents(self) -> list[DocumentSummary]:
        data = self._read()
        return [DocumentSummary(**document) for document in data["documents"].values()]

    def delete_document(self, document_id: str) -> bool:
        data = self._read()
        if document_id not in data["documents"]:
            return False
        del data["documents"][document_id]
        data["chunks"] = [
            chunk for chunk in data["chunks"] if chunk["document_id"] != document_id
        ]
        self._write(data)
        return True

    def search(self, query_embedding: list[float], *, top_k: int, min_score: float) -> list[SearchResult]:
        data = self._read()
        query = np.array(query_embedding, dtype=np.float32)
        query_norm = np.linalg.norm(query)
        if query_norm == 0:
            return []

        results: list[SearchResult] = []
        for raw in data["chunks"]:
            record = ChunkRecord(**raw)
            vector = np.array(record.embedding, dtype=np.float32)
            denom = query_norm * np.linalg.norm(vector)
            score = float(np.dot(query, vector) / denom) if denom else 0.0
            if score >= min_score:
                results.append(SearchResult(record=record, score=round(score, 4)))

        return sorted(results, key=lambda item: item.score, reverse=True)[:top_k]

    def _read(self) -> dict:
        return json.loads(self.path.read_text(encoding="utf-8"))

    def _write(self, data: dict) -> None:
        self.path.write_text(json.dumps(data, indent=2), encoding="utf-8")
