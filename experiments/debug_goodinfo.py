import os
import sys
import time
from playwright.sync_api import sync_playwright

def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        
    script_dir = os.path.dirname(os.path.abspath(__file__))
    session_path = os.path.join(script_dir, "goodinfo_session.json")
    config_path = os.path.join(script_dir, "goodinfo_config.json")
    
    # Load Custom Filter page
    target_url = "https://goodinfo.tw/tw/StockList.asp?MARKET_CAT=%E8%87%AA%E8%A8%8A%E7%AF%A5%E9%81%B8&INDUSTRY_CAT=%E8%87%AA%E8%A8%8A%E7%AF%A5%E9%81%B8"
        
    print(f"Loading URL: {target_url}")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            storage_state=session_path,
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = context.new_page()
        page.goto(target_url, wait_until="domcontentloaded", timeout=60000)
        time.sleep(3)
        
        # Check all select elements
        selects = page.locator("select").all()
        print(f"Found {len(selects)} select elements:")
        for idx, sel in enumerate(selects):
            sel_id = sel.get_attribute("id")
            name = sel.get_attribute("name")
            print(f"Select {idx}: id={sel_id}, name={name}")
            options = sel.locator("option").all()
            for opt in options:
                val = opt.get_attribute("value")
                text = opt.inner_text()
                # Print all options
                if val:
                    print(f"  value='{val}', text='{text}'")
        
        browser.close()

if __name__ == "__main__":
    main()
