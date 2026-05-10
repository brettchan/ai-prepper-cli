from __future__ import annotations

from pathlib import Path

from ai_prepper.indexing import build_index
from ai_prepper.models import ChunkRecord, SourceRecord


def test_build_index_writes_summary_links_and_error_table(tmp_path: Path) -> None:
    sources = [
        SourceRecord(
            source_id="src-001",
            source_type="local_file",
            origin="raw_files/spec.pdf",
            display_name="spec.pdf",
            normalized_name="spec",
            markdown_text="# Heading\n## Detail",
            metadata={"Author": "Alice"},
            status="converted",
        ),
        SourceRecord(
            source_id="src-002",
            source_type="web_url",
            origin="https://example.com/fail",
            display_name="https://example.com/fail",
            normalized_name="fail",
            status="failed",
            error_type="ConnectionError",
            error_message="bad | timeout",
        ),
    ]

    chunks = [
        ChunkRecord(
            source_id="src-001",
            source_name="spec.pdf",
            source_type="local_file",
            relative_path=Path("spec_chunk_001.md"),
            title="Heading",
            h1="Heading",
            h2=None,
            content="content",
        ),
        ChunkRecord(
            source_id="src-001",
            source_name="spec.pdf",
            source_type="local_file",
            relative_path=Path("spec_chunk_002.md"),
            title="Heading",
            h1="Heading",
            h2="Detail",
            content="content",
            oversized_block=True,
        ),
    ]

    index_path = build_index(tmp_path, sources, chunks)
    content = index_path.read_text(encoding="utf-8")

    assert "總來源數: 2" in content
    assert "[Heading](./spec_chunk_001.md)" in content
    assert "Heading (spec_chunk_002)" in content
    assert "[Oversized Block]" in content
    assert "bad \\| timeout" in content
