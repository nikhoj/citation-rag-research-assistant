from app.services.chunking import chunk_text


def test_chunk_text_preserves_short_text() -> None:
    assert chunk_text("A compact research note.", chunk_size=100, overlap=10) == [
        "A compact research note."
    ]


def test_chunk_text_overlaps_long_text() -> None:
    chunks = chunk_text("alpha beta gamma delta epsilon zeta eta theta", chunk_size=24, overlap=6)

    assert len(chunks) > 1
    assert all(chunks)
