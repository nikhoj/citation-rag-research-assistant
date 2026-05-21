import re

from app.models.schemas import (
    EvaluationRequest,
    EvaluationResponse,
    EvaluationResult,
    QueryRequest,
)
from app.services.rag import RAGService

TOKEN_RE = re.compile(r"[a-zA-Z][a-zA-Z0-9_'-]*")


def token_set(text: str) -> set[str]:
    return set(TOKEN_RE.findall(text.lower()))


def overlap_score(left: str, right: str) -> float:
    left_tokens = token_set(left)
    right_tokens = token_set(right)
    if not left_tokens or not right_tokens:
        return 0.0
    return len(left_tokens & right_tokens) / len(left_tokens | right_tokens)


class Evaluator:
    def __init__(self, rag: RAGService) -> None:
        self.rag = rag

    def evaluate(self, request: EvaluationRequest) -> EvaluationResponse:
        results: list[EvaluationResult] = []
        for case in request.cases:
            response = self.rag.answer(QueryRequest(question=case.question, top_k=request.top_k))
            context_text = " ".join(context.text for context in response.contexts)
            groundedness = overlap_score(response.answer, context_text)
            citation_ids = {citation.chunk_id for citation in response.citations}
            citation_recall = (
                len(citation_ids & set(case.required_citations)) / len(case.required_citations)
                if case.required_citations
                else 1.0 if response.citations else 0.0
            )
            answer_overlap = (
                overlap_score(response.answer, case.expected_answer)
                if case.expected_answer
                else None
            )
            passed = groundedness >= 0.15 and citation_recall >= 0.5
            if answer_overlap is not None:
                passed = passed and answer_overlap >= 0.1

            results.append(
                EvaluationResult(
                    question=case.question,
                    answer=response.answer,
                    groundedness=groundedness,
                    citation_recall=citation_recall,
                    answer_overlap=answer_overlap,
                    passed=passed,
                )
            )

        return EvaluationResponse(
            results=results,
            average_groundedness=sum(result.groundedness for result in results) / len(results),
            average_citation_recall=sum(result.citation_recall for result in results) / len(results),
            pass_rate=sum(1 for result in results if result.passed) / len(results),
        )
