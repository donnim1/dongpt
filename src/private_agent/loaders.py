from pathlib import Path

from private_agent.config import ensure_document_path


def load_text_file(path: Path, documents_dir: Path) -> str:
    document_path = ensure_document_path(path, documents_dir)

    return document_path.read_text(encoding="utf-8")


def discover_text_files(documents_dir: Path) -> list[Path]:
    return sorted(path.resolve() for path in documents_dir.rglob("*.txt") if path.is_file())


