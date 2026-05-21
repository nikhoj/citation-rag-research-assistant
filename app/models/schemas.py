from pydantic import BaseModel, Field


class Citation(BaseModel):
    document_id: str
    filename: str
    page: int
    chunk_id: str
    score: float
    quote: str


class RetrievedContext(Citation):
    text: str


class IngestResponse(BaseModel):
    document_id: str
    filename: str
    pages: int
    chunks_indexed: int


class DocumentSummary(BaseModel):
    document_id: str
    filename: str
    pages: int
    chunks: int


class DocumentListResponse(BaseModel):
    documents: list[DocumentSummary]


class QueryRequest(BaseModel):
    question: str = Field(min_length=3)
    top_k: int = Field(default=5, ge=1, le=20)
    min_score: float = Field(default=0.0, ge=0.0, le=1.0)


class QueryResponse(BaseModel):
    answer: str
    citations: list[Citation]
    contexts: list[RetrievedContext]
    model: str
    latency_ms: int


class EvaluationCase(BaseModel):
    question: str
    expected_answer: str | None = None
    required_citations: list[str] = Field(default_factory=list)


class EvaluationRequest(BaseModel):
    cases: list[EvaluationCase] = Field(min_length=1)
    top_k: int = Field(default=5, ge=1, le=20)


class EvaluationResult(BaseModel):
    question: str
    answer: str
    groundedness: float
    citation_recall: float
    answer_overlap: float | None
    passed: bool


class EvaluationResponse(BaseModel):
    results: list[EvaluationResult]
    average_groundedness: float
    average_citation_recall: float
    pass_rate: float
