from __future__ import annotations

from ai_prepper.config import AppConfig
from ai_prepper.conversion import build_converter, convert_source
from ai_prepper.discovery import discover_sources
from ai_prepper.indexing import build_index
from ai_prepper.models import RunResult
from ai_prepper.splitting import split_sources


def run(config: AppConfig) -> RunResult:
    config.mode_output_dir.mkdir(parents=True, exist_ok=True)

    sources = discover_sources(config.input_dir)
    if not sources:
        build_index(config.mode_output_dir, [], [])
        return RunResult(output_dir=config.mode_output_dir, sources=[], chunks=[])

    converter = build_converter()
    converted_sources = [convert_source(converter, source) for source in sources]
    chunks = split_sources(config.mode, converted_sources, config.mode_output_dir)
    build_index(config.mode_output_dir, converted_sources, chunks)
    return RunResult(
        output_dir=config.mode_output_dir,
        sources=converted_sources,
        chunks=chunks,
    )
