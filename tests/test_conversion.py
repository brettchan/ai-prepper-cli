from __future__ import annotations

from dataclasses import dataclass

from ai_prepper.conversion import convert_source
from ai_prepper.models import SourceRecord


@dataclass
class FakeResult:
    text_content: str
    metadata: dict[str, str] | None = None
    title: str | None = None
    authors: list[str] | None = None


class FakeConverter:
    def __init__(self) -> None:
        self.local_calls: list[str] = []
        self.web_calls: list[str] = []

    def convert_local(self, origin: str) -> FakeResult:
        self.local_calls.append(origin)
        return FakeResult(text_content="# Local", metadata={"language": "zh-TW"}, title="Local Title")

    def convert(self, origin: str) -> FakeResult:
        self.web_calls.append(origin)
        return FakeResult(text_content="# Web", authors=["Alice", "Bob"])


def test_convert_source_uses_convert_local_for_local_files() -> None:
    converter = FakeConverter()
    source = SourceRecord(
        source_id="src-001",
        source_type="local_file",
        origin="raw_files/spec.pdf",
        display_name="spec.pdf",
        normalized_name="spec",
    )

    updated = convert_source(converter, source)

    assert updated.status == "converted"
    assert converter.local_calls == ["raw_files/spec.pdf"]
    assert converter.web_calls == []
    assert updated.metadata["language"] == "zh-TW"
    assert updated.metadata["Title"] == "Local Title"


def test_convert_source_uses_convert_for_web_urls() -> None:
    converter = FakeConverter()
    source = SourceRecord(
        source_id="src-002",
        source_type="web_url",
        origin="https://example.com/spec",
        display_name="https://example.com/spec",
        normalized_name="example",
    )

    updated = convert_source(converter, source)

    assert updated.status == "converted"
    assert converter.local_calls == []
    assert converter.web_calls == ["https://example.com/spec"]
    assert updated.metadata["Authors"] == "Alice, Bob"
    assert updated.metadata["Original URL"] == "https://example.com/spec"
