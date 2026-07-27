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
        page.set_viewport_size({"width": 1280, "height": 1024})
        
        print("Loading page...")
        page.goto(user_url, wait_until="domcontentloaded", timeout=60000)
        time.sleep(5)
        
        # Print initial headers
        th_elements = page.locator("table#tblStockList thead tr th").all()
        headers = [th.inner_text().strip() for th in th_elements]
        print(f"Initial headers: {', '.join(headers[:10])}...")
        
        # Select option
        print("Selecting '自訂欄位_陳喬泓選股'...")
        page.locator("select#selSHEET").select_option("自訂欄位_陳喬泓選股")
        
        # Wait and check headers
        for i in range(1, 6):
            time.sleep(3)
            # Fetch headers
            th_elements = page.locator("table#tblStockList thead tr th").all()
            if th_elements:
                headers = [th.inner_text().strip() for th in th_elements]
                print(f"Time {i*3}s headers count: {len(headers)}")
                print(f"Time {i*3}s headers: {', '.join(headers[:10])}...")
            else:
                print(f"Time {i*3}s: No headers found")
                
        browser.close()

if __name__ == "__main__":
    main()
