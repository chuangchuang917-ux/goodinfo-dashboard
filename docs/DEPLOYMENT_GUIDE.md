# Goodinfo 股市儀表板 - 網路部署與手機遠端連線指南

本指南提供兩種最推薦且完全免費的部署方式，讓您能在手機、平板或外地電腦上隨時檢視選股儀表板與發動爬蟲。

---

## 🌟 方式一：Cloudflare Tunnel 一鍵外網連線 (推薦！手機可遠端發動爬蟲)

這是在保留本地爬蟲與 Chrome Cookie 情況下最方便的方式。

### 🚀 啟用步驟
1. 雙擊執行專案目錄下的 **[一鍵開啟外網連線.bat](file:///c:/Users/alber/Desktop/antigravity/%E4%B8%80%E9%8D%B5%E9%96%8B%E5%95%9F%E5%A4%96%E7%B6%B2%E9%80%A3%E7%B7%9A.bat)**。
2. 批次檔會自動：
   - 在背景啟動本地 API 服務器 (`http://localhost:8000`)
   - 透過 Cloudflare 建立安全的 HTTPS 穿透 Tunnel
3. 觀察跳出的黑底控制台視窗，找到類似以下的網址：
   ```text
   +-----------------------------------------------------------------------------------+
   | Your quick Tunnel has been created! Visit it at (links expire when process exits):|
   | https://xxx-xxx-xxx.trycloudflare.com                                             |
   +-----------------------------------------------------------------------------------+
   ```
4. 在手機或外地電腦開啟該網址加上 `/stock_dashboard.html`：
   👉 `https://xxx-xxx-xxx.trycloudflare.com/stock_dashboard.html`

### 📱 功能特色
- ✅ **全功能完整支援**：手機可瀏覽儀表板，點擊「⚡ 自動爬蟲」會遠端觸發家中電腦執行 Playwright 爬蟲更新數據！
- ✅ **完全免費且安全**：不需要設定路由器 IP 轉發或 Port Forwarding。

---

## 🌐 方式二：部署至 GitHub Pages (24 小時免費靜態託管)

若希望網頁 24 小時永遠在線（電腦關機時也能看數據），可託管於 GitHub Pages。

### 🚀 部署步驟

1. **建立 GitHub 儲存庫**：
   - 開啟 GitHub 並建立新的 Repository（例如命名為 `goodinfo-dashboard`），設為 Public。

2. **初始化並推動程式碼**：
   在 `goodinfo_crawler` 目錄執行以下指令：
   ```cmd
   cd c:\Users\alber\Desktop\antigravity\goodinfo_crawler
   git init
   git add .
   git commit -m "Initial commit for goodinfo dashboard"
   git branch -M main
   git remote add origin https://github.com/<您的GitHub帳號>/goodinfo-dashboard.git
   git push -u origin main
   ```

3. **開啟 GitHub Pages 服務**：
   - 進入 GitHub 專案的 **Settings** ➔ **Pages**。
   - 在 **Build and deployment** -> **Source** 選擇 `Deploy from a branch`。
   - Branch 選擇 `main` / `(root)` ➔ 點擊 **Save**。
   - 約 1~2 分鐘後，即可取得專屬網址：
     👉 `https://<您的GitHub帳號>.github.io/goodinfo-dashboard/stock_dashboard.html`

4. **日常更新數據流程**：
   - 本地電腦執行 `python main.py`（下載最新數據與重建儀表板）。
   - 執行更新指令：
     ```cmd
     git commit -am "Update stock scores and dashboard"
     git push
     ```
   - 靜態網頁即會在數秒內自動同步最新選股數據！
