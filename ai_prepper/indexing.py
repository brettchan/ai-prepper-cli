from __future__ import annotations

import re
from collections import defaultdict
from pathlib import Path

from ai_prepper.models import ChunkRecord, SourceRecord


def build_index(output_dir: Path, sources: list[SourceRecord], chunks: list[ChunkRecord]) -> Path:
    chunks_by_source: dict[str, list[ChunkRecord]] = defaultdict(list)
    for chunk in chunks:
        chunks_by_source[chunk.source_id].append(chunk)

    lines: list[str] = [
        "# INDEX",
        "",
        "## 總覽",
        "",
        f"- 總來源數: {len(sources)}",
        f"- 成功轉換: {sum(source.status == 'converted' for source in sources)}",
        f"- 轉換失敗: {sum(source.status == 'failed' for source in sources)}",
        "",
    ]

    if not sources:
        lines.extend(["- 尚未發現任何可處理來源", ""])

    for source in sources:
        lines.extend(_build_source_section(source, chunks_by_source.get(source.source_id, [])))

    failed_sources = [source for source in sources if source.status == "failed"]
    lines.extend(_build_error_section(failed_sources))

    index_path = output_dir / "INDEX.md"
    index_path.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
    return index_path


def _build_source_section(source: SourceRecord, chunks: list[ChunkRecord]) -> list[str]:
    source_label = {
        "local_file": "[Local File]",
        "web_url": "[Web URL]",
        "ebook": "[E-Book]",
    }[source.source_type]

    lines = [
        f"## {source.display_name}",
        "",
        f"- 類型: {source_label}",
        f"- 狀態: {source.status}",
        f"- 原始來源: {source.origin}",
    ]

    if source.metadata:
        for key, value in sorted(source.metadata.items()):
            lines.append(f"- {key}: {value}")

    outline = _extract_outline(source.markdown_text)
    if outline:
        lines.extend(["", "### 結構大綱", ""])
        for title in outline:
            lines.append(f"- {title}")

    if chunks:
        lines.extend(["", "### 快速跳轉", ""])
        for chunk in _deduplicate_chunk_titles(chunks):
            link = f"./{chunk.relative_path.as_posix()}"
            line = f"- [{chunk.title}]({link})"
            if chunk.oversized_block:
                line += " [Oversized Block]"
            lines.append(line)

    lines.append("")
    return lines


def _build_error_section(failed_sources: list[SourceRecord]) -> list[str]:
    lines = ["## 轉換失敗清單", "", "| 來源 | 錯誤類型 | 說明 |", "|------|----------|------|"]
    if not failed_sources:
        lines.append("| - | - | - |")
        lines.append("")
        return lines

    for source in failed_sources:
        error_type = source.error_type or "UnknownError"
        error_message = _escape_table_cell((source.error_message or "").replace("\n", " ").strip())
        lines.append(f"| {source.origin} | {error_type} | {error_message} |")
    lines.append("")
    return lines


def _extract_outline(text: str) -> list[str]:
    outline: list[str] = []
    if not text:
        return outline
    for line in text.splitlines():
        stripped = line.strip()
        if re.match(r"^#{1,2}\s+", stripped):
            outline.append(stripped)
    return outline


def _deduplicate_chunk_titles(chunks: list[ChunkRecord]) -> list[ChunkRecord]:
    title_counts: dict[str, int] = defaultdict(int)
    deduplicated: list[ChunkRecord] = []

    for chunk in chunks:
        title_counts[chunk.title] += 1
        if title_counts[chunk.title] == 1:
            deduplicated.append(chunk)
            continue

        deduplicated.append(
            ChunkRecord(
                source_id=chunk.source_id,
                source_name=chunk.source_name,
                source_type=chunk.source_type,
                relative_path=chunk.relative_path,
                title=f"{chunk.title} ({chunk.relative_path.stem})",
                h1=chunk.h1,
                h2=chunk.h2,
                content=chunk.content,
                oversized_block=chunk.oversized_block,
            )
        )

    return deduplicated


def _escape_table_cell(value: str) -> str:
    return value.replace("|", "\\|") or "-"
