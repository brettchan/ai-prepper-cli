from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(slots=True)
class SourceRecord:
    source_id: str
    source_type: str
    origin: str
    display_name: str
    normalized_name: str
    markdown_text: str = ""
    metadata: dict[str, str] = field(default_factory=dict)
    status: str = "pending"
    error_type: str | None = None
    error_message: str | None = None


@dataclass(slots=True)
class ChunkRecord:
    source_id: str
    source_name: str
    source_type: str
    relative_path: Path
    title: str
    h1: str | None
    h2: str | None
    content: str
    oversized_block: bool = False


@dataclass(slots=True)
class RunResult:
    output_dir: Path
    sources: list[SourceRecord]
    chunks: list[ChunkRecord]
