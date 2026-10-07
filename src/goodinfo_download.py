import os
import sys
import time
import json
from playwright.sync_api import sync_playwright

DEFAULT_TARGET_URL = "https://goodinfo.tw/tw/StockList.asp?MARKET_CAT=%E7%86%B1%E9%96%80%E6%8E%92%E8%A1%8C&INDUSTRY_CAT=%E6%88%90%E4%BA%A4%E5%83%B9+%28%E9%AB%98%E2%86%92%E4%BD%8E%29%40%40%E6%88%90%E4%BA%A4%E5%83%B9%40%40%E7%94%B1%E9%AB%98%E2%86%92%E4%BD%8E"

def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        
    script_dir = os.path.dirname(os.path.abspath(__file__))
    workspace_dir = os.path.dirname(script_dir)
    data_dir = os.path.join(workspace_dir, "data")
    
    session_path = os.path.join(data_dir, "goodinfo_session.json")
    if not os.path.exists(session_path):
        session_path = os.path.join(script_dir, "goodinfo_session.json")
        
    config_path = os.path.join(data_dir, "goodinfo_config.json")
    if not os.path.exists(config_path):
        config_path = os.path.join(script_dir, "goodinfo_config.json")
        
    output_path = os.path.join(workspace_dir, "Report.xls")

    target_url = DEFAULT_TARGET_URL
    if os.path.exists(config_path):
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                cfg = json.load(f)
                if cfg.get("target_url"):
                    target_url = cfg["target_url"]
        except Exception:
            pass

    print("==================================================================")
    print("🚀 開始自動下載 Goodinfo 全量 2,384 檔個股 38 欄自訂報表 (v7 最終穩定版)")
    print("==================================================================")
    print(f"🔗 目標網址: {target_url}")
    print(f"💾 輸出路徑: {output_path}")
    print("==================================================================")

    with sync_playwright() as p:
        print("正在啟動瀏覽器...")
        try:
            browser = p.chromium.launch(
                channel="chrome",
                headless=False,
                args=[
                    "--disable-blink-features=AutomationControlled",
                    "--no-sandbox",
                    "--disable-setuid-sandbox",
                    "--disable-dev-shm-usage"
                ]
            )
        except Exception:
            browser = p.chromium.launch(
                headless=False,
                args=[
                    "--disable-blink-features=AutomationControlled",
                    "--no-sandbox",
                    "--disable-setuid-sandbox",
                    "--disable-dev-shm-usage"
                ]
            )
        
        context_opts = {
            "viewport": {"width": 1440, "height": 900}
        }
        if os.path.exists(session_path):
            context_opts["storage_state"] = session_path
            print("🔑 已成功載入使用者 Goodinfo 登入憑證！")

        context = browser.new_context(**context_opts)
        page = context.new_page()

        print("正在導航至 Goodinfo 股票頁面...")
        try:
            page.goto(target_url, wait_until="domcontentloaded", timeout=45000)
        except Exception as e:
            print(f"⚠️ 頁面加載提醒: {e}")

        print("等待 Cloudflare 驗證與網頁選單載入 (select#selSHEET)...")
        for attempt in range(25):
            try:
                page.wait_for_selector("select#selSHEET", timeout=3000)
                if page.locator("select#selSHEET").count() > 0:
                    print("✅ 網頁與選單已成功載入！")
                    break
            except Exception:
                time.sleep(1)
        else:
            page.wait_for_selector("select#selSHEET", timeout=10000)

        # === Step 1: 切換自訂欄位，並等待 AJAX postback 完全靜止 ===
        print("正在選取自訂欄位群組 '自訂欄位_陳喬泓選股'...")
        page.locator("select#selSHEET").select_option(value="自訂欄位_陳喬泓選股")
        
        # 先等表頭出現確認切換生效
        try:
            page.wait_for_selector("th:has-text('毛利')", timeout=20000)
            print("✅ 自訂欄位 (含毛利率) 已出現！")
        except Exception:
            time.sleep(5)
            print("⚠️ 表頭超時，繼續...")
        
        # 再等 10 秒，確保 selRANK CSS widget 渲染完成 (比 networkidle 更穩定)
        print("等待 selRANK 渲染完成 (10 秒)...")
        time.sleep(10)
        print("✅ 等待完成！")

        # === Step 2: 讀取並設定 selRANK 全部顯示 ===
        print("正在選取名次範圍「全部顯示」...")
        try:
            # 優先使用 Playwright 原生 select_option，指定 '99999' (全部顯示)
            page.select_option("select#selRANK", value="99999")
            print("✅ 已選取 select#selRANK (value=99999)！")
        except Exception as e:
            print(f"⚠️ 原生 select_option 提醒: {e}，使用 JS 強制設定 99999...")
            page.evaluate("""
                (function() {
                    var sel = document.querySelector('select#selRANK');
                    if (!sel) sel = document.querySelector('#selRANK');
                    if (sel) {
                        sel.value = '99999';
                        sel.dispatchEvent(new Event('change', {bubbles: true}));
                    }
                })()
            """)
            print("✅ JS 強制設定 99999 完成！")

        print("等待全量台股數據載入 (約 30~60 秒)...")
        try:
            page.wait_for_function(
                "document.querySelectorAll('table#tblStockList tbody tr').length > 1000",
                timeout=90000
            )
            row_count = page.eval_on_selector_all("table#tblStockList tbody tr", "r => r.length")
            print(f"✅ 全量數據載入完成！共 {row_count} 行，額外等待 5 秒確保穩定...")
            time.sleep(5)
        except Exception as e:
            try:
                row_count = page.eval_on_selector_all("table#tblStockList tbody tr", "r => r.length")
            except Exception:
                row_count = 0
            print(f"⚠️ 等待提醒: {e}，目前 {row_count} 行")
            if row_count < 500:
                print("❌ 資料量不足，放棄匯出。請稍後重試。")
                browser.close()
                sys.exit(1)

        print("正在觸發「匯出XLS」報表下載...")
        with page.expect_download(timeout=35000) as download_info:
            export_select = page.locator("select.sel_opt_black").last
            export_select.select_option(label="匯出XLS")

        download = download_info.value
        download.save_as(output_path)
        file_size = os.path.getsize(output_path)
        print(f"✅ 成功下載報表！檔案大小: {file_size / (1024 * 1024):.2f} MB")
        if file_size < 1_000_000:
            print("⚠️ 警告：檔案較小，可能只含部分數據（未全量）。請重新執行。")
        else:
            print("🎉 全量 2,380+ 檔台股資料下載成功！")

        browser.close()

if __name__ == "__main__":
    main()
