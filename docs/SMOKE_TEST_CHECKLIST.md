# Smoke Test Checklist

Use this checklist after Python and `uv` are available.

## Prerequisites

- `uv` is installed and reachable on PATH
- Python 3.10+ is available
- Project dependencies are synced with `uv sync --extra dev`

## Minimal Inputs

- One local PDF or DOCX under `raw_files/`
- One URL in `raw_files/urls.txt`
- Optional one EPUB to validate metadata and structure retention

## Commands

```powershell
uv run prepper.py --mode claude --verbose
uv run prepper.py --mode codex --verbose
uv run pytest
```

## Expected Results

- A new folder is created under `processed_md/{mode}/{timestamp}/`
- At least one chunk file is created for each successful source
- `INDEX.md` exists and lists:
  - source type
  - status
  - quick links
  - failed sources if any
- A single failed source does not stop the entire run
- Codex mode does not split fenced code blocks in the middle

## Failure Triage

- If `uv` or Python is missing, resolve environment setup first
- If document conversion fails, inspect `INDEX.md` error table
- If chunking looks wrong, inspect source Markdown and mode-specific splitter behavior
