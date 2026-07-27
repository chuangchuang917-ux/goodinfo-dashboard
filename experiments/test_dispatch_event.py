import os
import sys
import time
from playwright.sync_api import sync_playwright

def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        
    script_dir = os.path.dirname(os.path.abspath(__file__))
    session_path = os.path.join(script_dir, "goodinfo_session.json")
    user_url = "https://goodinfo.tw/tw/StockList.asp?MARKET_CAT=%E7%86%B1%E9%96%80%E6%8E%92%E8%A1%8C&INDUSTRY_CAT=%E6%88%90%E4%BA%A4%E5%83%B9+%28%E9%AB%98%E2%86%92%E4%BD%8E%29%40%40%E6%88%90%E4%BA%A4%E5%83%B9%40%40%E7%94%B1%E9%AB%98%E2%86%92%E4%BD%8E"

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            storage_state=session_path,
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = context.new_page()
        page.goto(user_url, wait_until="domcontentloaded", timeout=60000)
        time.sleep(5)
        
        # 1. Select "自訂欄位_陳喬泓選股" via dispatchEvent
        print("Selecting custom columns sheet...")
        page.eval_on_selector("select#selSHEET", "el => { el.value = '自訂欄位_陳喬泓選股'; el.dispatchEvent(new Event('change')); }")
        
        # Wait for table to reload
        print("Waiting for custom columns to load...")
        page.wait_for_selector("th:has-text('產業別')", timeout=25000)
        time.sleep(3)
        
        # 2. Select "全部顯示" via dispatchEvent
        print("Selecting '全部顯示' (Show All)...")
        page.eval_on_selector("select#selRANK", "el => { el.value = '99999'; el.dispatchEvent(new Event('change')); }")
        
        # Wait for table to reload with all stocks
        print("Waiting for all stocks to reload...")
        time.sleep(8)
        
        # Print table row count
        rows = page.locator("table#tblStockList tbody tr").count()
        print(f"Table row count: {rows} (expected around 2000+)")
        
        browser.close()

if __name__ == "__main__":
    main()
