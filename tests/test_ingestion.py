from pathlib import Path

from private_agent.ingestion import ingest_text_documents


def test_ingest_text_documents_returns_chunks_with_source_metadata(tmp_path: Path) -> None:
    documents_dir = tmp_path / "data" / "documents"
    documents_dir.mkdir(parents=True)
    notes = documents_dir / "notes.txt"
    notes.write_text("one two three four", encoding="utf-8")

    chunks = ingest_text_documents(documents_dir, chunk_size=2)

    assert len(chunks) == 2
    assert chunks[0].text == "one two"
    assert chunks[0].source_path == notes.resolve()
    assert chunks[0].chunk_index == 0
    assert chunks[1].text == "three four"
    assert chunks[1].source_path == notes.resolve()
    assert chunks[1].chunk_index == 1