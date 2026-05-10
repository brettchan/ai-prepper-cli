# STATUS

## Current Snapshot

- Current Milestone: `M6 completed`
- Current Status: `completed`

## Milestone Log

### M0 - 規則與追蹤底座

- Current Status: `completed`
- Completed:
  - Added project-level `AGENTS.md`
  - Added `STATUS.md` as the restart checkpoint file
  - Added reusable AGENTS rules template for future projects
- Not Completed:
  - None
- TODO / Next Steps:
  - Continue with environment verification and core pipeline hardening
- Test Summary:
  - File presence and structure will be verified after implementation
- Risks / Exceptions:
  - None at this milestone
- Resume Instructions:
  - Start from `AGENTS.md`, `STATUS.md`, and the core Python modules under `ai_prepper/`

### M1 - 執行環境與依賴驗證

- Current Status: `completed`
- Completed:
  - Confirmed this machine currently exposes `git`
  - Confirmed `python`, `py`, `uv`, and `winget` were not initially available on PATH in the current shell
  - Found a usable Python interpreter at `C:\Program Files\pgAdmin 4\v6\python\python.exe`
  - Installed project dependencies into a workspace-local target for direct validation
  - Installed a workspace-local `uv` binary and verified `uv lock`, `uv sync --extra dev`, and `uv run`
- Not Completed:
  - None
- TODO / Next Steps:
  - Continue core pipeline hardening and smoke validation
- Test Summary:
  - `compileall` passed
  - `uv lock` succeeded
  - `uv sync --extra dev` succeeded with workspace-scoped cache
- Risks / Exceptions:
  - This workspace needed custom cache paths because default user profile cache locations were access-restricted
- Resume Instructions:
  - Reuse the validated `.venv` or rerun `uv sync --extra dev`

### M2 - 輸入發現與轉檔層

- Current Status: `completed`
- Completed:
  - Added missing-directory handling for source discovery
  - Added hidden/ignored file filtering
  - Added stable source typing for `local_file`, `ebook`, and `web_url`
  - Added unique normalized source names to avoid output file collisions
  - Switched local sources to `markitdown.convert_local()` and URLs to `markitdown.convert()`
  - Added metadata extraction and URL metadata preservation
  - Added empty-content failure handling without aborting the whole batch
- Not Completed:
  - EPUB-specific metadata enrichment beyond what `markitdown` already returns
- TODO / Next Steps:
  - Maintain this behavior while improving chunking and index output
- Test Summary:
  - Unit tests cover discovery, conversion path selection, and metadata extraction
  - Local HTML smoke conversion succeeded
- Risks / Exceptions:
  - EPUB title/author availability depends on what the converter returns for a given source
- Resume Instructions:
  - Start from `ai_prepper/discovery.py` and `ai_prepper/conversion.py`

### M3 - 三種切割模式收斂

- Current Status: `completed`
- Completed:
  - Preserved Gemini bundle behavior with source markers
  - Kept Claude header-first splitting and parent header annotation
  - Fixed Codex overlap so it only applies within the same source
  - Preserved fenced code blocks as atomic units for Codex mode
  - Added local token fallback behavior so splitter setup does not fail when remote tokenizer assets are unavailable
- Not Completed:
  - None
- TODO / Next Steps:
  - Keep validating chunk quality with larger real-world samples
- Test Summary:
  - Unit test covers Codex overlap isolation across sources
  - `claude`, `codex`, and `gemini` smoke runs all produced output successfully
- Risks / Exceptions:
  - Token estimation remains approximate by design
- Resume Instructions:
  - Start from `ai_prepper/splitting.py`

### M4 - 索引、輸出與使用文件

- Current Status: `completed`
- Completed:
  - `INDEX.md` now includes empty-source summary handling
  - Metadata output is stable and sorted
  - Duplicate quick-link titles are disambiguated
  - Error table values are escaped for Markdown safety
  - README updated with recovery workflow, validation guidance, and restricted-environment notes
  - Added reusable AGENTS rules template and smoke-test checklist
- Not Completed:
  - None
- TODO / Next Steps:
  - Expand docs only when new behavior is introduced
- Test Summary:
  - Unit test covers summary, quick links, deduplicated titles, and escaped errors
  - Smoke `INDEX.md` confirmed generated output is readable and traceable
- Risks / Exceptions:
  - Generated quick links are flat rather than deeply nested by heading hierarchy
- Resume Instructions:
  - Start from `ai_prepper/indexing.py`, `README.md`, and `docs/`

### M5 - 測試、硬化與交付封板

- Current Status: `completed`
- Completed:
  - Added pytest coverage for discovery, conversion, splitting, and indexing
  - Added smoke-test source material under `examples/`
  - Verified `uv run pytest` passes
  - Verified `uv run prepper.py` works for `claude`, `codex`, and `gemini`
  - Verified generated outputs appear under `processed_md/{mode}/{timestamp}/`
- Not Completed:
  - Broader format smoke tests for PDF, DOCX, EPUB, and live URL were not executed in this round
- TODO / Next Steps:
  - Run broader real-document validation when representative project samples are available
- Test Summary:
  - `6 passed` under pytest
  - Smoke runs succeeded for all three modes on `examples/SMOKE_SAMPLE.html`
- Risks / Exceptions:
  - Optional media-related dependencies may emit `ffmpeg` warnings even when document-processing scenarios succeed
- Resume Instructions:
  - Use `STATUS.md` plus the latest generated artifacts in `processed_md/` as the recovery checkpoint

### M6 - GitHub publishing readiness

- Current Status: `completed`
- Completed:
  - Hardened `.gitignore` to exclude `raw_files/` contents while preserving placeholders
  - Added common IDE, environment, coverage, and OS junk ignores for safer publishing
  - Tightened `README.md` with clearer public-facing use cases
  - Added a shortest-path first-run validation flow to `README.md`
- Not Completed:
  - Git repository initialization and first push were not executed in this milestone
- TODO / Next Steps:
  - Initialize local git history
  - Create the GitHub repository
  - Push the first commit to a private repo, then decide whether to publish publicly
- Test Summary:
  - Manually verified ignore coverage for environment files, local inputs, and generated outputs
  - Manually verified `README.md` now includes use case framing and a first-run validation path
- Risks / Exceptions:
  - Public release still depends on a final human review of project documents before push
- Resume Instructions:
  - Start from `.gitignore`, `README.md`, and then proceed with `git init` plus GitHub remote setup
