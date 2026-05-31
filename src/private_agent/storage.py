import sqlite3
from pathlib import Path

from private_agent.ingestion import DocumentChunk


class ChunkStore:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path

    def initialize(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        with sqlite3.connect(self.db_path) as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS chunks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    text TEXT NOT NULL,
                    source_path TEXT NOT NULL,
                    chunk_index INTEGER NOT NULL
                )
                """
            )

    def replace_chunks(self, chunks: list[DocumentChunk]) -> None:
        with sqlite3.connect(self.db_path) as connection:
            connection.execute("DELETE FROM chunks")
            connection.executemany(
                """
                INSERT INTO chunks (text, source_path, chunk_index)
                VALUES (?, ?, ?)
                """,
                [
                    (chunk.text, str(chunk.source_path), chunk.chunk_index)
                    for chunk in chunks
                ],
            )

    def list_chunks(self) -> list[DocumentChunk]:
        with sqlite3.connect(self.db_path) as connection:
            rows = connection.execute(
                """
                SELECT text, source_path, chunk_index
                FROM chunks
                ORDER BY id
                """
            ).fetchall()

        return [
            DocumentChunk(
                text=row[0],
                source_path=Path(row[1]),
                chunk_index=row[2],
            )
            for row in rows
        ]