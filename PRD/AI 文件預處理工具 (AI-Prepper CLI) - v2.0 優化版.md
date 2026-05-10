\#\#\# 需求說明：AI 文件預處理工具 (AI-Prepper CLI) \- v2.0 優化版

\---

\#\#\#\# 1\. 專案目標

開發一個整合型 CLI 工具，基於 Python，自動將本地多格式文件（含 Office、PDF、EPUB、HTML）與線上網頁轉換為乾淨的 Markdown 格式。根據目標 AI 模型（Gemini、Claude、Codex）的特性進行智慧切割，並產出全域索引表以便後續分析。

\---

\#\#\#\# 2\. 技術棧 (Tech Stack)

\- 核心語言：Python 3.10+  
\- 環境管理：使用 uv（Python 現代依賴管理工具），確保換機無痛、環境隔離與一鍵安裝依賴  
\- 格式轉換：Microsoft markitdown（支援 Office, PDF, EPUB, HTML/URL）  
  \- 注意：Image、Audio 輸入為 markitdown 支援的格式，但本版本不處理此類輸入，請預先排除  
\- 文本切割：langchain-text-splitters（使用 MarkdownHeaderTextSplitter 與 RecursiveCharacterTextSplitter）  
\- 輸出格式：乾淨的 Markdown 檔案

\---

\#\#\#\# 3\. 核心功能需求

\*\*A. 智慧批次輸入與辨識 (Smart Ingestion & Batch Processing)\*\*

工具需掃描指定資料夾（預設 raw\_files/），支援三種輸入來源並自動辨識轉換：

1\. 本地檔案：掃描資料夾下的 .docx, .xlsx, .pptx, .pdf, .epub, .html  
2\. 線上網址 (URL)：如果輸入字串以 http:// 或 https:// 開頭，自動調用 markitdown 的網路抓取功能  
3\. 批次網址檔：若 raw\_files/ 內存在 urls.txt，則逐行讀取網址並轉換

辨識邏輯偽代碼（供實作參考）：

def process\_source(source: str) \-\> str:  
    """辨識輸入來源並呼叫 markitdown 轉換，回傳 Markdown 字串"""  
    try:  
        if source.startswith(("http://", "https://")):  
            \# 線上網址：調用 markitdown 網路抓取  
            result \= md.convert(source)  
        elif source.endswith(".epub"):  
            \# EPUB 電子書：調用 markitdown 轉換（保留章節結構）  
            result \= md.convert(source)  
        else:  
            \# 本地一般檔案（docx/xlsx/pptx/pdf/html 等）  
            result \= md.convert(source)  
        return result.text\_content  
    except Exception as e:  
        log\_error(source, str(e))  
        return None  \# 單一來源失敗不中斷整體流程

備註：三種來源目前均呼叫 md.convert()，差異在於後續的切割策略（見 B 節）而非轉換本身。失敗的來源需記錄至 error log，並在 INDEX.md 的 Error 區塊中列出。

\---

\*\*B. 三大智慧切割模式 (Processing Modes)\*\*

執行工具時需支援參數 \--mode，並執行以下策略：

\*\*gemini 模式（長文本優化）\*\*

\- 不切割：保留檔案（含網頁、電子書）完整內容  
\- 合併處理：將所有來源合併為單一大檔（上限參考 Gemini 1.5 的 1M token 限制；建議單檔不超過 800k tokens 以留緩衝）  
\- 標籤註記：每個來源前後需加上 \[Source: Filename/URL\] 標籤  
\- langchain 參數：此模式不切割，無需設定 splitter

\---

\*\*claude 模式（結構邏輯優化）\*\*

\- 階層切割：優先根據 Markdown 標題（\#、\#\#）進行切割；針對 EPUB/HTML：優先保留章節結構  
\- 語意重疊：每個 chunk 設定約 10% 的 overlap，確保邏輯不中斷  
\- 父級標籤：每個 chunk 頂部需自動標註其來源路徑與所屬的 H1/H2 父級標題

langchain 參數建議值：

from langchain\_text\_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

\# 第一層：依標題切割  
header\_splitter \= MarkdownHeaderTextSplitter(  
    headers\_to\_split\_on=\[("\#", "H1"), ("\#\#", "H2")\]  
)

\# 第二層：對過長的段落進行遞迴切割  
chunk\_size \= 4000        \# tokens（約 3,000 中文字）  
chunk\_overlap \= 400      \# 10% overlap  
recursive\_splitter \= RecursiveCharacterTextSplitter(  
    chunk\_size=chunk\_size,  
    chunk\_overlap=chunk\_overlap,  
    separators=\["\\n\\n", "\\n", "。", ".", " ", ""\]  
)

每個 chunk 頂部自動插入父級標籤格式：  
\<\!-- Source: raw\_files/ASPICE\_PAM31.pdf | H1: 第3章 工程流程 | H2: 3.2 系統需求分析 \--\>

\---

\*\*codex 模式（開發片段優化）\*\*

\- 遞迴字元切割：以 token 長度為基準（目標 4k–8k tokens）  
\- 固定重疊率：設定 15% 的 overlap  
\- 自然斷點與特別處理：優先在段落 \\n\\n 或句號處切割，避免切斷程式碼區塊或重要定義；確保程式碼區塊（\`\`\` 包裹）不被中途切斷

langchain 參數建議值：

from langchain\_text\_splitters import RecursiveCharacterTextSplitter

chunk\_size \= 6000        \# tokens（4k–8k 中間值）  
chunk\_overlap \= 900      \# 15% overlap

codex\_splitter \= RecursiveCharacterTextSplitter(  
    chunk\_size=chunk\_size,  
    chunk\_overlap=chunk\_overlap,  
    separators=\["\\n\\n", "\\n", "。", ".", " ", ""\],  
    keep\_separator=True   \# 保留分隔符號，避免切斷語意  
)

程式碼區塊保護邏輯：切割前需掃描文本，將 \`\`\` 包裹的程式碼區塊標記為不可切割單元（atomic block）；若程式碼區塊本身超過 chunk\_size，則整塊保留不強制切割，並於 INDEX.md 中標記為 \[Oversized Block\]。

\---

\*\*C. 全域索引表生成 (Advanced Auto-Indexing)\*\*

完成所有轉換後，自動在輸出資料夾生成一份 INDEX.md。內容需包含：

\- 總清單與狀態：總檔案清單與轉換狀態，並區分來源分類（\[Local File\]、\[Web URL\]、\[E-Book\]）  
\- 元數據：網址需記錄原始連結；電子書需記錄書名與作者（若有）  
\- 結構大綱：提取每個檔案的結構大綱（H1/H2 標題）  
\- 快速跳轉：提供各標題/章節/網頁段落對應到本地輸出 Markdown 片段的相對路徑連結

快速跳轉格式範例：  
\#\# ASPICE\_PAM31.pdf  
\- \[第3章 工程流程\](./processed\_md/claude/20260509/ASPICE\_PAM31\_chunk\_003.md)  
  \- \[3.2 系統需求分析\](./processed\_md/claude/20260509/ASPICE\_PAM31\_chunk\_004.md)

\- Error 區塊：列出所有轉換失敗的來源，並記錄錯誤原因

Error 區塊格式範例：  
\#\# 轉換失敗清單  
| 來源 | 錯誤類型 | 說明 |  
|------|----------|------|  
| https://example.com/page | ConnectionError | 連線逾時（timeout=30s） |

\---

\#\#\#\# 4\. 無痛換機設計 (Portability)

\- 提供 pyproject.toml，確保 uv 能一鍵安裝依賴  
\- 所有路徑使用相對路徑，以執行指令時的工作目錄（CWD）為基準；建議使用者固定從專案根目錄執行 \`uv run prepper.py\`，不使用 Path(\_\_file\_\_).parent 以避免不同執行方式造成路徑混亂  
\- 輸出資料夾結構：processed\_md/{mode}/{timestamp}/

\---

\#\#\#\# 5\. 開發提示 (For Codex/Cursor)

請實作具備良好 Error Handling 的 prepper.py：

\- 網路抓取需加入 try-except 邏輯，避免單一 URL 失敗導致任務中斷  
\- 失敗項目需寫入 failed\_sources 列表，並於最終 INDEX.md 的 Error 區塊中輸出  
\- 切割邏輯需符合 langchain 最新最佳實踐（參數見第 3 節 B），維持語意完整性  
\- 處理 HTML 時需妥善保護程式碼區塊（\`\`\` 包裹內容不可被切割）  
\- 各 chunk 輸出檔名格式：{原始檔名}\_{chunk\_index:03d}.md，例如 ASPICE\_PAM31\_chunk\_003.md

\---

\#\#\#\# 6\. 說明文件需求 (README.md)

需包含以下章節，確保開發者與使用者均能理解：

\- 快速開始：如何安裝 uv 並啟動工具  
\- 檔案與網址放置規範：原始檔案與 urls.txt 的存放路徑  
\- 模式說明與 EPUB 注意：解釋三種模式的適用情境，並提醒大型電子書轉換建議（EPUB 建議使用 gemini 或 claude 模式）  
\- 環境恢復（維護建議）：如何透過 uv run 自動下載依賴並重建環境  
\- 顧問開發筆記（專屬章節）：  
  \- 「為什麼這樣切？」：記錄特定文件（如 ASPICE）選用特定模式的邏輯  
  \- 「Token 節省術」：說明本地轉檔對於 AI Token 成本的效益

\---

v2.0 修訂說明：  
\- 第 2 節：標註 Image/Audio 為本版不支援項目  
\- 第 3 節 A：補充偽代碼的說明備註，明確三種來源的辨識邏輯與失敗處理機制  
\- 第 3 節 B：補充各模式的 langchain 具體參數值（chunk\_size、chunk\_overlap）；新增 gemini 模式合併 token 上限說明；新增 codex 模式程式碼區塊保護邏輯  
\- 第 3 節 C：補充 INDEX.md 快速跳轉的具體格式範例；新增 Error 區塊規格與格式範例  
\- 第 4 節：明確路徑基準為 CWD，補充執行方式建議  
\- 第 5 節：補充 chunk 輸出檔名格式規範  
