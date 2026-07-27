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
        
        # Check option list under select#selSHEET
        options = page.locator("select#selSHEET option").all()
        print(f"Found {len(options)} options in selSHEET:")
        found_target = False
        for idx, opt in enumerate(options):
            val = opt.get_attribute("value")
            text = opt.inner_text().strip()
            if "陳喬泓選股" in text or "陳喬泓選股" in str(val) or "自訂" in text or "自訂" in str(val):
                print(f"  Option {idx}: value='{val}', text='{text}'")
                found_target = True
                
        if not found_target:
            print("No matching custom option found.")
            
        page.screenshot(path=os.path.join(script_dir, "sheet_select_check.png"))
        print("sheet_select_check.png saved.")
        
        browser.close()

if __name__ == "__main__":
    main()
