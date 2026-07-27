# Specification: Goodinfo Crawler 架構重構與自動化流水線 (goodinfo_crawler)

## Problem Statement

使用者在 `goodinfo_crawler` 專案中，面臨專案檔案極度散亂的問題（高達 75 個檔案擠在根目錄），包含大量測試除錯腳本、快照與過期截圖。這導致：
1. **維護困難**：難以一眼識別何者為正式運行的生產程式碼。
2. **操作繁瑣**：缺乏統一運行入口，更新報表需要手動依序執行多個 Python 腳本。
3. **資安風險**：包含 Cookie 與 Session 的敏感 JSON 檔案直接暴露在根目錄且缺少版控忽略規則。

## Solution

將 `goodinfo_crawler` 進行生產等級（Production-Ready）的模組化重構：
1. **分層結構**：劃分 `src/`, `data/`, `experiments/`, `assets/`, `docs/` 資料夾，使職責分離。
2. **統一自動化 Pipeline**：提供 `main.py` 一鍵執行「Cookie 解密匯入 ➔ 自動化爬蟲下載 ➔ 個股評分計算 ➔ 生成 HTML 儀表板」完整流程。
3. **資安與版控維護**：配置 `.gitignore` 確保敏感憑證與產出暫存檔不外洩。

## User Stories

1. **作為投資人/使用者**，我希望能夠執行單一指令（`python main.py`），以便一次性自動更新最新的股市數據報表與評分儀表板，減少手動分段執行的繁瑣過程。
2. **作為開發者/維護者**，我希望專案的生產程式碼集中在 `src/` 目錄，以便快速定位與維護核心業務邏輯。
3. **作為開發者**，我希望過往的測試與偵錯腳本被歸檔在 `experiments/` 目錄，以便在不破壞根目錄清潔的情況下保留歷史調試紀錄。
4. **作為開源/專案管理人員**，我希望 Session 敏感檔案與測試截圖能自動被 `.gitignore` 排除，以確保個人憑證安全性。

## Implementation Decisions

- **目錄劃分規範**：
  - `src/`：存放主程式邏輯 (`import_chrome_cookies.py`, `goodinfo_download.py`, `score_stocks.py`, `build_dashboard.py`, `create_group_and_fields.py` 等)。
  - `data/`：存放設定檔 (`goodinfo_config.json`) 與暫存 Session (`goodinfo_session.json`)。
  - `experiments/`：歸檔所有 40 個 `test_*.py`, `debug_*.py`, `inspect_*.py`, `find_*.py` 除錯腳本。
  - `assets/`：存放 15 個偵錯圖片 (`screenshots/`) 及 DOM 快照 (`snapshots/`)。
  - `docs/`：存放技術規格書 (`spec.md`) 與歷史開發紀錄 (`docs/logs/`)。

- **Pipeline 管線設計 (`main.py`)**：
  - 採用 `subprocess.run` 依序調度：
    1. `src/import_chrome_cookies.py`
    2. `src/goodinfo_download.py`
    3. `src/score_stocks.py`
    4. `src/build_dashboard.py`
  - 具備步驟異常中斷機制，若任意環節回傳非 0 狀態碼即停止管道並告警。

- **資安隔離**：
  - 建立 `.gitignore` 規範，明確排除 `data/goodinfo_session.json` 與 `Report.xls`。

## Testing Decisions

- **單元/整合測試範疇**：
  - 測試 `main.py` 能否在根目錄順利引導跨目錄腳本執行。
  - 驗證 `goodinfo_session.json` 能否正確被 `src/goodinfo_download.py` 讀取並成功免登入導航至 Goodinfo 目標網頁。
  - 驗證自動下載回來的 `Report.xls` 經 `score_stocks.py` 計算後能正確產出 `stock_dashboard.html`。

## Out of Scope

- 變更 `goodinfo_download.py` 的 Playwright 爬蟲核心防封鎖邏輯與 DOM 選擇器機制。
- 修改 Goodinfo 財務指標評分演算法 (`score_stocks.py`) 的權重分配。

## Further Notes

- 本重構保持了對既有執行邏輯的 100% 相容性，原本獨立呼叫單一腳本的功能不受影響。
