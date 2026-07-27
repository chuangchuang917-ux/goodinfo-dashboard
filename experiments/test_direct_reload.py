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
        
        # Call ReloadStockList directly with SHEET=自訂欄位_陳喬泓選股 and RANK=99999
        print("Calling ReloadStockList directly with SHEET=自訂欄位_陳喬泓選股 and RANK=99999...")
        query_string = (
            "SEARCH_WORD=&SHEET=自訂欄位_陳喬泓選股&SHEET2=日&RPT_TIME=最新資料&"
            "MARKET_CAT=熱門排行&"
            "INDUSTRY_CAT=成交價 (高→低)@@成交價@@由高→低&"
            "STOCK_CODE=&SORT_FIELD=&SORT=&RANK=99999"
        )
        page.evaluate(f"ReloadStockList('{query_string}')")
        
        # Wait for table to reload
        print("Waiting 10 seconds for table reload...")
        time.sleep(10)
        
        # Print table headers
        th_elements = page.locator("table#tblStockList thead tr th").all()
        if th_elements:
            headers = [th.inner_text().strip() for th in th_elements]
            print(f"Headers: {', '.join(headers[:10])}...")
        else:
            print("No headers found.")
            
        # Print table row count
        rows = page.locator("table#tblStockList tbody tr").count()
        print(f"Table row count: {rows}")
        
        # Take a screenshot to inspect
        page.screenshot(path=os.path.join(script_dir, "direct_reload_check.png"))
        print("direct_reload_check.png saved.")
        
        browser.close()

if __name__ == "__main__":
    main()
