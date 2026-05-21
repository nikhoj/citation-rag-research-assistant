import logging

from openai import OpenAI

from app.core.config import settings
from app.models.schemas import RetrievedContext

logger = logging.getLogger(__name__)


SYSTEM_PROMPT = """You are a citation-grounded research assistant.
Answer only from the provided context. Cite sources inline as [source: page].
If the context is insufficient, say what is missing."""


class AnswerGenerator:
    def __init__(self) -> None:
        self.client = OpenAI(api_key=settings.openai_api_key) if settings.openai_api_key else None

    @property
    def model_name(self) -> str:
        return settings.openai_model if self.client else "local-extractive"

    def generate(self, question: str, contexts: list[RetrievedContext]) -> str:
        if not contexts:
            return "I could not find relevant context in the indexed documents."

        if self.client:
            return self._generate_with_openai(question, contexts)

        best = contexts[0]
        citation = f"[{best.filename}: page {best.page}]"
        supporting = " ".join(context.text for context in contexts[:3])
        return (
            f"Based on the indexed sources, {supporting[:900].strip()} "
            f"{citation}"
        )

    def _generate_with_openai(self, question: str, contexts: list[RetrievedContext]) -> str:
        context_block = "\n\n".join(
            f"Source: {item.filename}, page {item.page}, chunk {item.chunk_id}\n{item.text}"
            for item in contexts
        )
        response = self.client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": f"Question: {question}\n\nContext:\n{context_block}",
                },
            ],
            temperature=0.1,
        )
        answer = response.choices[0].message.content
        return answer or "The model returned an empty answer."
