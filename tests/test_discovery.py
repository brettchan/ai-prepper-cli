from __future__ import annotations

from pathlib import Path

from ai_prepper.discovery import discover_sources


def test_discover_sources_collects_supported_inputs_and_unique_names(tmp_path: Path, monkeypatch) -> None:
    raw_dir = tmp_path / "raw_files"
    raw_dir.mkdir()
    (raw_dir / "spec.pdf").write_text("pdf", encoding="utf-8")
    (raw_dir / "book.epub").write_text("epub", encoding="utf-8")
    (raw_dir / "notes.txt").write_text("ignore", encoding="utf-8")
    (raw_dir / ".hidden").mkdir()
    (raw_dir / ".hidden" / "secret.pdf").write_text("hidden", encoding="utf-8")
    (raw_dir / "nested").mkdir()
    (raw_dir / "nested" / "spec.docx").write_text("docx", encoding="utf-8")
    (raw_dir / "urls.txt").write_text("# comment\nhttps://example.com/a\n", encoding="utf-8")

    monkeypatch.chdir(tmp_path)
    sources = discover_sources(raw_dir)

    assert [source.source_type for source in sources] == ["ebook", "local_file", "local_file", "web_url"]
    assert [source.display_name for source in sources[:3]] == ["book.epub", "spec.docx", "spec.pdf"]
    assert [source.normalized_name for source in sources] == ["book", "spec", "spec_2", "example.com_a"]


def test_discover_sources_returns_empty_for_missing_directory(tmp_path: Path) -> None:
    assert discover_sources(tmp_path / "missing") == []
