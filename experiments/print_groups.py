import os
import sys
import time
from playwright.sync_api import sync_playwright

def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        
    script_dir = os.path.dirname(os.path.abspath(__file__))
    session_path = os.path.join(script_dir, "goodinfo_session.json")
    setting_url = "https://goodinfo.tw/tw/PersonalSetting.asp?RPT_CAT=MY_FIELD"

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            storage_state=session_path,
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = context.new_page()
        page.goto(setting_url, wait_until="domcontentloaded", timeout=60000)
        time.sleep(5) # Wait for AJAX group list to load
        
        # Print all links in #txtFieldGrpList
        links = page.locator("#txtFieldGrpList a").all()
        print(f"Found {len(links)} links in group list:")
        for idx, lnk in enumerate(links):
            print(f"  Link {idx}: Text='{lnk.inner_text()}'")
            
        browser.close()

if __name__ == "__main__":
    main()
