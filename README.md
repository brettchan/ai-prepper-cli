# AI-Prepper CLI

將混合格式文件與網址轉成 AI 可直接使用的 Markdown，並依據目標模型特性輸出不同切割結果。

適合的使用情境：

- 將 PDF、Office、HTML、EPUB 或網頁內容整理成可餵給 Claude、Gemini、Codex 的 Markdown
- 在正式丟給模型前，先保留來源、章節結構與輸出索引，降低後續追查成本
- 建立可重複、可恢復的文件預處理流程，而不是每次手動整理資料

本專案同時內建中斷可恢復工作流：

- 專案規則請看 `AGENTS.md`
- 目前進度與下一步請看 `STATUS.md`
- 未來新專案可複製的規則片段請看 `docs/AGENTS_RULES_TEMPLATE.md`

## 快速開始

1. 安裝 `uv`
2. 在專案根目錄執行 `uv sync --extra dev`
3. 放入原始檔案後執行 `uv run prepper.py --mode claude --verbose`
4. 若要驗證測試，執行 `uv run pytest`

## 第一次使用的最短驗證路徑

如果你只是想先確認工具有正常工作，照下面做即可：

1. 放一個 `.html`、`.pdf`、`.docx` 或 `.epub` 到 `raw_files/`
2. 執行 `uv run prepper.py --mode claude --verbose`
3. 打開 `processed_md/claude/{timestamp}/INDEX.md`
4. 確認 `INDEX.md` 內有來源摘要、章節 outline、chunk 連結與錯誤清單

## 安裝 `uv`（一般個人電腦）

以下說明假設你的電腦可以正常連網，且沒有公司代理、防火牆或權限限制。

### Windows

使用 PowerShell 執行：

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

安裝完成後，關閉目前 PowerShell 視窗並重新開啟，再確認：

```powershell
uv --version
```

### macOS / Linux

使用 Terminal 執行：

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

安裝完成後重新開啟終端機，再確認：

```bash
uv --version
```

若 `uv --version` 能正常顯示版本號，就可以回到本專案目錄執行：

```powershell
uv sync --extra dev
```

參考官方文件：

- [uv installation](https://docs.astral.sh/uv/getting-started/installation/)
- [uv Python management](https://docs.astral.sh/uv/guides/install-python/)

## 專案資料夾說明

目前專案根目錄下保留的資料夾用途如下：

| 資料夾 | 用途 |
|--------|------|
| `ai_prepper/` | 工具主程式模組，包含來源掃描、轉檔、切割、索引與 CLI 流程 |
| `docs/` | 補充文件，例如 AGENTS 規則模板與 smoke test 清單 |
| `PRD/` | 原始需求規格文件與專案背景資料 |
| `processed_md/` | 工具輸出目錄，會產生各 mode 的 Markdown 結果與 `INDEX.md` |
| `raw_files/` | 使用者放原始檔案與 `urls.txt` 的地方 |
| `tests/` | pytest 測試案例，供回歸驗證與交接維護使用 |
| `.venv/` | `uv sync` 建立的本地虛擬環境，保留後可隨時直接執行工具 |
| `.uv-cache/` | `uv` 套件與建置快取；在受限制或特殊環境下可避免重複下載 |

補充說明：

- `processed_md/` 和 `raw_files/` 屬於使用與輸出區，不是核心程式碼。
- `.venv/` 與 `.uv-cache/` 屬於本機執行環境；若你重視「現在隨時可直接跑」，建議保留。
- 若要分享給朋友使用，通常不需要一起交付 `.venv/` 與 `.uv-cache/`，只要對方能自行執行 `uv sync --extra dev` 即可。

## 檔案與網址放置規範

- 本地文件請放在 `raw_files/`
- 批次網址請放在 `raw_files/urls.txt`
- 支援副檔名：`.docx`, `.xlsx`, `.pptx`, `.pdf`, `.epub`, `.html`, `.htm`

## 模式說明與 EPUB 注意

| 模式 | 適用情境 | 輸出策略 |
|------|----------|----------|
| `gemini` | 長文本總覽、一次餵給大上下文模型 | 盡量合併為少量大檔，來源間加標籤 |
| `claude` | 需要保留章節與脈絡 | 先按 Markdown 標題切，再做遞迴切割 |
| `codex` | 程式、規格、開發分析 | 以較大 chunk 切割，保護程式碼區塊 |

EPUB 通常章節較完整，優先建議使用 `gemini` 或 `claude` 模式，不建議一開始就用 `codex` 模式做細碎切割。

### 範例指令

```powershell
uv run prepper.py --mode gemini
uv run prepper.py --mode claude --timestamp 20260509_210000
uv run prepper.py --mode codex --input-dir raw_files --output-dir processed_md --verbose
```

## 環境恢復（維護建議）

- 新機器只要進入專案根目錄後執行 `uv sync --extra dev`
- 日常使用建議固定從根目錄執行 `uv run prepper.py`
- 依賴更新後可重新執行 `uv lock` 與 `uv sync`
- 若中斷後要恢復，先看 `STATUS.md`
- 若在受限制的 Windows 環境中遇到 `uv` cache 權限問題，可先設定 `UV_CACHE_DIR` 到專案內路徑後再執行

## 顧問開發筆記

### 為什麼這樣切？

- `claude` 模式適合像 ASPICE、醫療法規、流程文件這種章節結構明確的資料，因為後續追查脈絡時比較穩定。
- `codex` 模式保留較大 chunk，適合把需求、規格、程式碼片段放在同一上下文裡讓代理做分析。

### Token 節省術

- 本地先轉成 Markdown，通常可比直接貼 Office/PDF 原始內容更省 token。
- 結構化 chunk 能避免每次都把整份文件重新丟進模型。

## 已知限制

- 本工具目前不處理 Image / Audio 輸入，即使轉換器底層支援也不納入本版範圍。
- token 數量使用 `tiktoken` 近似估算，不是每家模型的官方專屬 tokenizer。
- 在受限制環境中，`uv` 或部分第三方套件可能需要自訂 cache 路徑才能正常運作。
- `markitdown[all]` 會帶入額外多媒體依賴；若系統未安裝 `ffmpeg`，可能出現警告，但不影響目前文件處理主流程。

## 驗證建議

- Smoke test 清單請看 `docs/SMOKE_TEST_CHECKLIST.md`
- 每次重要里程碑完成後，請同步更新 `STATUS.md`

## 輸出結果

- 所有結果輸出到 `processed_md/{mode}/{timestamp}/`
- 每次執行都會產生 `INDEX.md`，用來查看來源、狀態、結構與錯誤清單

最常見的檢查方式：

- 先看 `INDEX.md` 是否列出所有來源
- 再隨機打開 1 到 2 個 chunk，確認標題、來源註記與內容切割是否合理
