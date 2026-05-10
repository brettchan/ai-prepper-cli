from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from ai_prepper.config import SUPPORTED_EXTENSIONS
from ai_prepper.models import SourceRecord
from ai_prepper.utils import slugify_filename

IGNORED_FILENAMES = {"urls.txt", "thumbs.db", "desktop.ini"}


def discover_sources(raw_dir: Path) -> list[SourceRecord]:
    if not raw_dir.exists():
        return []

    sources: list[SourceRecord] = []
    name_counters: defaultdict[str, int] = defaultdict(int)

    for file_path in sorted(raw_dir.rglob("*"), key=lambda path: path.as_posix().lower()):
        if not file_path.is_file():
            continue
        if _should_skip_file(file_path, raw_dir):
            continue
        if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue
        source_type = "ebook" if file_path.suffix.lower() == ".epub" else "local_file"
        relative_origin = _to_relative_origin(file_path)
        sources.append(
            SourceRecord(
                source_id=f"src-{len(sources) + 1:03d}",
                source_type=source_type,
                origin=relative_origin,
                display_name=file_path.name,
                normalized_name=_unique_normalized_name(slugify_filename(file_path.stem), name_counters),
            )
        )

    urls_file = raw_dir / "urls.txt"
    if urls_file.exists():
        for line in urls_file.read_text(encoding="utf-8").splitlines():
            url = line.strip()
            if not url or url.startswith("#"):
                continue
            sources.append(
                SourceRecord(
                    source_id=f"src-{len(sources) + 1:03d}",
                    source_type="web_url",
                    origin=url,
                    display_name=url,
                    normalized_name=_unique_normalized_name(
                        slugify_filename(url.replace("https://", "").replace("http://", "").replace("/", "_")),
                        name_counters,
                    ),
                )
            )

    return sources


def _should_skip_file(file_path: Path, root_dir: Path) -> bool:
    if file_path.name.lower() in IGNORED_FILENAMES:
        return True

    try:
        relative_parts = file_path.relative_to(root_dir).parts
    except ValueError:
        relative_parts = file_path.parts

    return any(part.startswith(".") for part in relative_parts)


def _to_relative_origin(file_path: Path) -> str:
    try:
        return file_path.relative_to(Path.cwd()).as_posix()
    except ValueError:
        return file_path.resolve().as_posix()


def _unique_normalized_name(base_name: str, counters: defaultdict[str, int]) -> str:
    counters[base_name] += 1
    if counters[base_name] == 1:
        return base_name
    return f"{base_name}_{counters[base_name]}"
