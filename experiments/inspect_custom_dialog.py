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
        time.sleep(3)
        
        # Click the link using force=True to bypass floating ad pointer interception
        page.get_by_text("(自訂欄位)").first.click(force=True)
        time.sleep(4)
        
        # Check all select elements in detail
        selects = page.locator("select").all()
        print(f"Found {len(selects)} select elements:")
        for idx, sel in enumerate(selects):
            sel_id = sel.get_attribute("id")
            name = sel.get_attribute("name")
            
            options = sel.locator("option").all()
            opt_details = []
            for opt in options:
                val = opt.get_attribute("value")
                text = opt.inner_text()
                selected = opt.get_attribute("selected")
                opt_details.append(f"{text} ({val}){' [SELECTED]' if selected is not None else ''}")
                
            print(f"\nSelect {idx}: id={sel_id}, name={name}")
            print(f"  Options: {', '.join(opt_details)}")
            
        browser.close()

if __name__ == "__main__":
    main()
