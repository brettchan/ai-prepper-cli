from __future__ import annotations

import argparse
import logging
from pathlib import Path

from ai_prepper.config import AppConfig, default_timestamp
from ai_prepper.runner import run


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Convert mixed files into AI-ready Markdown chunks.")
    parser.add_argument("--mode", choices=["gemini", "claude", "codex"], required=True)
    parser.add_argument("--input-dir", default="raw_files")
    parser.add_argument("--output-dir", default="processed_md")
    parser.add_argument("--timestamp", default=default_timestamp())
    parser.add_argument("--verbose", action="store_true")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO if args.verbose else logging.WARNING, format="%(message)s")

    config = AppConfig(
        mode=args.mode,
        input_dir=Path.cwd() / args.input_dir,
        output_root=Path.cwd() / args.output_dir,
        timestamp=args.timestamp,
        verbose=args.verbose,
    )

    try:
        result = run(config)
    except Exception as exc:
        logging.error("Run failed: %s", exc)
        return 1

    converted_count = sum(source.status == "converted" for source in result.sources)
    failed_count = sum(source.status == "failed" for source in result.sources)

    logging.warning("Output directory: %s", result.output_dir)
    logging.warning("Sources processed: %s", len(result.sources))
    logging.warning("Sources converted: %s", converted_count)
    logging.warning("Sources failed: %s", failed_count)
    logging.warning("Chunks written: %s", len(result.chunks))
    return 0
