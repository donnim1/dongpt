from pathlib import Path

from private_agent.ingestion import DocumentChunk
from private_agent.storage import ChunkStore


def test_chunk_store_saves_and_lists_chunks(tmp_path: Path) -> None:
    db_path = tmp_path / "private_agent.db"
    source = tmp_path / "data" / "documents" / "notes.txt"
    chunks = [
        DocumentChunk(text="one two", source_path=source, chunk_index=0),
        DocumentChunk(text="three four", source_path=source, chunk_index=1),
    ]

    store = ChunkStore(db_path)
    store.initialize()
    store.replace_chunks(chunks)

    saved = store.list_chunks()

    assert saved == chunks


def test_chunk_store_replace_chunks_removes_old_chunks(tmp_path: Path) -> None:
    db_path = tmp_path / "private_agent.db"
    first_source = tmp_path / "data" / "documents" / "old.txt"
    second_source = tmp_path / "data" / "documents" / "new.txt"

    store = ChunkStore(db_path)
    store.initialize()
    store.replace_chunks(
        [
            DocumentChunk(text="old chunk", source_path=first_source, chunk_index=0),
        ]
    )

    store.replace_chunks(
        [
            DocumentChunk(text="new chunk", source_path=second_source, chunk_index=0),
        ]
    )

    saved = store.list_chunks()

    assert saved == [
        DocumentChunk(text="new chunk", source_path=second_source, chunk_index=0),
    ]
