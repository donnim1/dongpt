import pytest

from private_agent.chunking import chunk_text


@pytest.mark.parametrize("chunk_size", [0, -1])
def test_chunk_text_rejects_invalid_chunk_size(chunk_size: int) -> None:
    with pytest.raises(ValueError, match="chunk_size"):
        chunk_text("one two three", chunk_size=chunk_size)


def test_chunk_text_splits_words_into_fixed_size_chunks() -> None:
    text = "one two three four five six"

    chunks = chunk_text(text, chunk_size=3)

    assert chunks == ["one two three", "four five six"]
    
    
def test_chunk_text_returns_empty_list_for_blank_text() -> None:
    chunks = chunk_text("   \n\t  ", chunk_size=3)

    assert chunks == []