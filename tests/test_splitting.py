from __future__ import annotations

from pathlib import Path

import ai_prepper.splitting as splitting
from ai_prepper.models import SourceRecord


class FakeRecursiveSplitter:
    def __init__(self, **_: object) -> None:
        pass

    def split_text(self, text: str) -> list[str]:
        if "source-one" in text:
            return ["first chunk one", "second chunk one"]
        return ["first chunk two", "second chunk two"]


def test_codex_overlap_does_not_bleed_across_sources(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(splitting, "RecursiveCharacterTextSplitter", FakeRecursiveSplitter)
    monkeypatch.setattr(splitting, "tail_by_tokens", lambda text, _: "TAIL" if "first chunk" in text else "")

    sources = [
        SourceRecord(
            source_id="src-001",
            source_type="local_file",
            origin="raw_files/source-one.pdf",
            display_name="source-one.pdf",
            normalized_name="source-one",
            markdown_text="source-one body",
            status="converted",
        ),
        SourceRecord(
            source_id="src-002",
            source_type="local_file",
            origin="raw_files/source-two.pdf",
            display_name="source-two.pdf",
            normalized_name="source-two",
            markdown_text="source-two body",
            status="converted",
        ),
    ]

    chunks = splitting.split_for_codex(sources, tmp_path)

    assert "TAIL" in chunks[1].content
    assert "TAIL" not in chunks[2].content
    assert len(list(tmp_path.glob("*.md"))) == 4
