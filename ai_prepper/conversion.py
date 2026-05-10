from __future__ import annotations

from typing import Any

from ai_prepper.models import SourceRecord

try:
    from markitdown import MarkItDown
except ImportError:  # pragma: no cover - handled at runtime
    MarkItDown = None


def build_converter() -> "MarkItDown":
    if MarkItDown is None:
        raise RuntimeError("markitdown 尚未安裝。請先執行 `uv sync`。")
    return MarkItDown(enable_plugins=False)


def convert_source(md: "MarkItDown", source: SourceRecord) -> SourceRecord:
    try:
        if source.source_type == "web_url":
            result = md.convert(source.origin)
        else:
            result = md.convert_local(source.origin)

        source.markdown_text = (getattr(result, "text_content", "") or "").strip()
        source.metadata = _extract_metadata(result, source)
        if not source.markdown_text:
            raise ValueError("Converted content is empty.")
        source.status = "converted"
    except Exception as exc:  # pragma: no cover - depends on external converter/input
        source.status = "failed"
        source.error_type = type(exc).__name__
        source.error_message = str(exc)
    return source


def _extract_metadata(result: Any, source: SourceRecord) -> dict[str, str]:
    metadata: dict[str, str] = {}

    raw_metadata = getattr(result, "metadata", None)
    if isinstance(raw_metadata, dict):
        for key, value in raw_metadata.items():
            normalized = _normalize_metadata_value(value)
            if normalized:
                metadata[str(key)] = normalized

    for key in ("title", "author", "authors"):
        value = getattr(result, key, None)
        normalized = _normalize_metadata_value(value)
        if normalized:
            metadata[key.title()] = normalized

    if source.source_type == "web_url":
        metadata.setdefault("Original URL", source.origin)

    return metadata


def _normalize_metadata_value(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, str):
        cleaned = value.strip()
        return cleaned or None
    if isinstance(value, (list, tuple, set)):
        parts = [str(item).strip() for item in value if str(item).strip()]
        return ", ".join(parts) if parts else None
    if isinstance(value, (int, float, bool)):
        return str(value)
    return None
