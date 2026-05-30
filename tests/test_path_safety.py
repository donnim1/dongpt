from pathlib import Path

import pytest

from private_agent.config import ConfigError, ensure_document_path


def test_document_path_inside_documents_dir_is_allowed(tmp_path: Path) -> None:
    documents_dir = tmp_path / "data" / "documents"
    target = documents_dir / "notes.txt"

    resolved = ensure_document_path(target, documents_dir)

    assert resolved == target.resolve()


def test_document_path_outside_documents_dir_is_rejected(tmp_path: Path) -> None:
    documents_dir = tmp_path / "data" / "documents"
    outside_file = tmp_path / "Desktop" / "secret.txt"

    with pytest.raises(ConfigError, match="documents directory"):
        ensure_document_path(outside_file, documents_dir)


def test_document_path_traversal_is_rejected(tmp_path: Path) -> None:
    documents_dir = tmp_path / "data" / "documents"
    traversal = documents_dir / ".." / ".." / "secret.txt"

    with pytest.raises(ConfigError, match="documents directory"):
        ensure_document_path(traversal, documents_dir)