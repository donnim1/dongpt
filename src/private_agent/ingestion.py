from dataclasses import dataclass
from pathlib import Path

from private_agent.chunking import chunk_text
from private_agent.loaders import discover_text_files, load_text_file


@dataclass(frozen=True)
class DocumentChunk:
    text: str
    source_path: Path
    chunk_index: int


def ingest_text_documents(documents_dir: Path, *, chunk_size: int) -> list[DocumentChunk]:
    chunks: list[DocumentChunk] = []

    for text_file in discover_text_files(documents_dir):
        text = load_text_file(text_file, documents_dir)

        for chunk_index, chunk in enumerate(chunk_text(text, chunk_size=chunk_size)):
            chunks.append(
                DocumentChunk(
                    text=chunk,
                    source_path=text_file,
                    chunk_index=chunk_index,
                )
            )

    return chunks