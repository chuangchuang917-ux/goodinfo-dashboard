import os
import sys
import time
import urllib.parse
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
        
        # Construct parameters
        sheet_val = urllib.parse.quote("自訂欄位_陳喬泓選股")
        sheet2_val = urllib.parse.quote("日")
        rpt_time_val = urllib.parse.quote("最新資料")
        market_cat_val = urllib.parse.quote("熱門排行")
        industry_cat_val = urllib.parse.quote("成交價 (高→低)@@成交價@@由高→低")
        
        query_string = (
            f"SEARCH_WORD=&SHEET={sheet_val}&SHEET2={sheet2_val}&RPT_TIME={rpt_time_val}&"
            f"MARKET_CAT={market_cat_val}&"
            f"INDUSTRY_CAT={industry_cat_val}&"
            f"STOCK_CODE=&SORT_FIELD=&SORT=&RANK=99999"
        )
        
        print(f"Calling ReloadStockList with query: {query_string}")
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
        
        browser.close()

if __name__ == "__main__":
    main()
