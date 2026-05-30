from pathlib import Path

from private_agent.loaders import load_text_file

import pytest

from private_agent.config import ConfigError

def test_load_text_file_reads_text_inside_documents_dir(tmp_path: Path) -> None:
    documents_dir = tmp_path / "data" / "documents"
    documents_dir.mkdir(parents=True)
    text_file = documents_dir / "notes.txt"
    text_file.write_text("private notes", encoding="utf-8")

    text = load_text_file(text_file, documents_dir)

    assert text == "private notes"
    
             
def test_load_text_file_rejects_file_outside_documents_dir(tmp_path: Path) -> None:
    documents_dir = tmp_path / "data" / "documents"
    documents_dir.mkdir(parents=True)
    outside_file = tmp_path / "Desktop" / "secret.txt"
    outside_file.parent.mkdir()
    outside_file.write_text("sensitive", encoding="utf-8")

    with pytest.raises(ConfigError, match="documents directory"):
        load_text_file(outside_file, documents_dir)