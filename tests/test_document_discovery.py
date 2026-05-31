from pathlib import Path

from private_agent.loaders import discover_text_files


def test_discover_text_files_returns_txt_files_in_documents_dir(tmp_path: Path) -> None:
    documents_dir = tmp_path / 'data' / 'documents'
    documents_dir.mkdir(parents=True)
    notes = documents_dir / "notes.txt"
    report = documents_dir / "report.txt"
    ignored = documents_dir / "image.png"

    notes.write_text("notes", encoding="utf-8")
    report.write_text("report", encoding="utf-8")
    ignored.write_text("not text", encoding="utf-8")

    files = discover_text_files(documents_dir)

    assert files == [notes.resolve(), report.resolve()]
    
    
def test_discover_text_files_includes_nested_txt_files(tmp_path: Path) -> None:
    documents_dir = tmp_path / "data" / "documents"
    nested_dir = documents_dir / "notes"
    nested_dir.mkdir(parents=True)
    nested_file = nested_dir / "meeting.txt"
    nested_file.write_text("meeting notes", encoding="utf-8")

    files = discover_text_files(documents_dir)

    assert files == [nested_file.resolve()]