from __future__ import annotations

import re
from pathlib import Path

from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

from ai_prepper.models import ChunkRecord, SourceRecord
from ai_prepper.utils import estimate_tokens, tail_by_tokens


GEMINI_CHUNK_LIMIT = 800_000
CLAUDE_CHUNK_SIZE = 4_000
CLAUDE_OVERLAP = 400
CODEX_CHUNK_SIZE = 6_000
CODEX_OVERLAP = 900
CODE_BLOCK_PATTERN = re.compile(r"```.*?```", re.DOTALL)


def split_sources(mode: str, sources: list[SourceRecord], output_dir: Path) -> list[ChunkRecord]:
    converted = [source for source in sources if source.status == "converted" and source.markdown_text]
    if mode == "gemini":
        return split_for_gemini(converted, output_dir)
    if mode == "claude":
        return split_for_claude(converted, output_dir)
    if mode == "codex":
        return split_for_codex(converted, output_dir)
    raise ValueError(f"Unsupported mode: {mode}")


def split_for_gemini(sources: list[SourceRecord], output_dir: Path) -> list[ChunkRecord]:
    chunks: list[ChunkRecord] = []
    bundle_parts: list[str] = []
    bundle_tokens = 0
    bundle_index = 1

    for source in sources:
        content = (
            f"# Source: {source.source_id} | {source.display_name}\n"
            f"[Source: {source.origin}]\n\n"
            f"{source.markdown_text}\n\n"
            f"[/Source]\n"
        )
        content_tokens = estimate_tokens(content)

        if bundle_parts and bundle_tokens + content_tokens > GEMINI_CHUNK_LIMIT:
            relative_path = Path(f"combined_{bundle_index:03d}.md")
            chunks.extend(_write_gemini_bundle(bundle_parts, relative_path, output_dir, bundle_index, sources))
            bundle_parts = []
            bundle_tokens = 0
            bundle_index += 1

        bundle_parts.append(content)
        bundle_tokens += content_tokens

    if bundle_parts:
        relative_path = Path(f"combined_{bundle_index:03d}.md")
        chunks.extend(_write_gemini_bundle(bundle_parts, relative_path, output_dir, bundle_index, sources))

    return chunks


def _write_gemini_bundle(
    bundle_parts: list[str],
    relative_path: Path,
    output_dir: Path,
    bundle_index: int,
    all_sources: list[SourceRecord],
) -> list[ChunkRecord]:
    content = "\n".join(bundle_parts).strip() + "\n"
    _write_chunk_file(output_dir / relative_path, content)

    source_refs_in_bundle = [
        line.removeprefix("# Source: ").strip()
        for line in content.splitlines()
        if line.startswith("# Source: ")
    ]
    source_lookup = {source.source_id: source for source in all_sources}
    bundle_chunks: list[ChunkRecord] = []
    for source_ref in source_refs_in_bundle:
        source_id, source_name = [part.strip() for part in source_ref.split("|", maxsplit=1)]
        matched = source_lookup[source_id]
        title = f"{source_name} (bundle {bundle_index:03d})"
        bundle_chunks.append(
            ChunkRecord(
                source_id=matched.source_id,
                source_name=matched.display_name,
                source_type=matched.source_type,
                relative_path=relative_path,
                title=title,
                h1=source_name,
                h2=None,
                content=content,
            )
        )
    return bundle_chunks


def split_for_claude(sources: list[SourceRecord], output_dir: Path) -> list[ChunkRecord]:
    chunks: list[ChunkRecord] = []
    header_splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=[("#", "H1"), ("##", "H2")],
        strip_headers=False,
    )
    recursive_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CLAUDE_CHUNK_SIZE,
        chunk_overlap=CLAUDE_OVERLAP,
        separators=["\n\n", "\n", "。", ".", " ", ""],
        length_function=estimate_tokens,
    )

    for source in sources:
        header_docs = header_splitter.split_text(source.markdown_text)
        split_docs = recursive_splitter.split_documents(header_docs)
        for index, document in enumerate(split_docs, start=1):
            h1 = document.metadata.get("H1")
            h2 = document.metadata.get("H2")
            relative_path = Path(f"{source.normalized_name}_chunk_{index:03d}.md")
            content = _build_parent_header(source.origin, h1, h2) + document.page_content.strip() + "\n"
            _write_chunk_file(output_dir / relative_path, content)
            chunks.append(
                ChunkRecord(
                    source_id=source.source_id,
                    source_name=source.display_name,
                    source_type=source.source_type,
                    relative_path=relative_path,
                    title=h2 or h1 or relative_path.stem,
                    h1=h1,
                    h2=h2,
                    content=content,
                )
            )
    return chunks


def split_for_codex(sources: list[SourceRecord], output_dir: Path) -> list[ChunkRecord]:
    chunks: list[ChunkRecord] = []
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CODEX_CHUNK_SIZE,
        chunk_overlap=CODEX_OVERLAP,
        separators=["\n\n", "\n", "。", ".", " ", ""],
        keep_separator=True,
        length_function=estimate_tokens,
    )

    for source in sources:
        protected_text, code_blocks = _protect_code_blocks(source.markdown_text)
        oversized_placeholders = {
            placeholder for placeholder, block in code_blocks.items() if estimate_tokens(block) > CODEX_CHUNK_SIZE
        }
        split_texts = splitter.split_text(protected_text)
        previous_content = ""
        for index, split_text in enumerate(split_texts, start=1):
            restored = _restore_code_blocks(split_text, code_blocks).strip()
            if not restored:
                continue
            if previous_content:
                overlap = tail_by_tokens(previous_content, CODEX_OVERLAP)
                if overlap and overlap not in restored:
                    restored = f"{overlap}\n\n{restored}"
            relative_path = Path(f"{source.normalized_name}_chunk_{index:03d}.md")
            oversized = any(placeholder in split_text for placeholder in oversized_placeholders)
            h1 = _extract_first_heading(restored, 1)
            h2 = _extract_first_heading(restored, 2)
            content = _build_parent_header(source.origin, h1, h2) + restored + "\n"
            _write_chunk_file(output_dir / relative_path, content)
            chunks.append(
                ChunkRecord(
                    source_id=source.source_id,
                    source_name=source.display_name,
                    source_type=source.source_type,
                    relative_path=relative_path,
                    title=_first_heading_or_filename(restored, relative_path),
                    h1=h1,
                    h2=h2,
                    content=content,
                    oversized_block=oversized,
                )
            )
            previous_content = restored
    return chunks


def _protect_code_blocks(text: str) -> tuple[str, dict[str, str]]:
    blocks: dict[str, str] = {}

    def replacer(match: re.Match[str]) -> str:
        placeholder = f"CODE_BLOCK_PLACEHOLDER_{len(blocks) + 1:04d}"
        blocks[placeholder] = match.group(0)
        return f"\n\n{placeholder}\n\n"

    return CODE_BLOCK_PATTERN.sub(replacer, text), blocks


def _restore_code_blocks(text: str, code_blocks: dict[str, str]) -> str:
    restored = text
    for placeholder, block in code_blocks.items():
        restored = restored.replace(placeholder, block)
    return restored


def _build_parent_header(source: str, h1: str | None, h2: str | None) -> str:
    parts = [f"Source: {source}"]
    if h1:
        parts.append(f"H1: {h1}")
    if h2:
        parts.append(f"H2: {h2}")
    return f"<!-- {' | '.join(parts)} -->\n\n"


def _write_chunk_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _extract_first_heading(text: str, level: int) -> str | None:
    pattern = re.compile(rf"^{'#' * level}\s+(.+)$", re.MULTILINE)
    match = pattern.search(text)
    return match.group(1).strip() if match else None


def _first_heading_or_filename(text: str, path: Path) -> str:
    return _extract_first_heading(text, 1) or _extract_first_heading(text, 2) or path.stem
