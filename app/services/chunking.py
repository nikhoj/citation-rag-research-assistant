import re


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def chunk_text(text: str, *, chunk_size: int, overlap: int) -> list[str]:
    normalized = normalize_text(text)
    if not normalized:
        return []
    if chunk_size <= overlap:
        raise ValueError("chunk_size must be greater than overlap")

    chunks: list[str] = []
    start = 0
    while start < len(normalized):
        end = min(start + chunk_size, len(normalized))
        window = normalized[start:end]

        if end < len(normalized):
            sentence_end = max(window.rfind(". "), window.rfind("? "), window.rfind("! "))
            if sentence_end > chunk_size * 0.5:
                end = start + sentence_end + 1
                window = normalized[start:end]

        chunks.append(window.strip())
        if end == len(normalized):
            break
        start = max(0, end - overlap)

    return chunks
