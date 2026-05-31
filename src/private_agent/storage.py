import json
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
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS embeddings (
                    chunk_id INTEGER PRIMARY KEY,
                    vector_json TEXT NOT NULL,
                    FOREIGN KEY (chunk_id) REFERENCES chunks (id) ON DELETE CASCADE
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

    def replace_embeddings(self, embeddings: list[list[float]]) -> None:
        with sqlite3.connect(self.db_path) as connection:
            chunk_ids = [
                row[0]
                for row in connection.execute(
                    """
                    SELECT id
                    FROM chunks
                    ORDER BY id
                    """
                ).fetchall()
            ]
    
            if len(embeddings) != len(chunk_ids):
                raise ValueError("embedding count must match chunk count")
            connection.execute("DELETE FROM embeddings")
            connection.executemany(
                """
                INSERT INTO embeddings (chunk_id, vector_json)
                VALUES (?, ?)
                """,
                [
                    (chunk_id, json.dumps(embedding))
                    for chunk_id, embedding in zip(chunk_ids, embeddings, strict=True)
                ],
            )

    def list_embeddings(self) -> list[list[float]]:
        with sqlite3.connect(self.db_path) as connection:
            rows = connection.execute(
                """
                SELECT embeddings.vector_json
                FROM embeddings
                JOIN chunks ON chunks.id = embeddings.chunk_id
                ORDER BY chunks.id
                """
            ).fetchall()

        return [json.loads(row[0]) for row in rows]
