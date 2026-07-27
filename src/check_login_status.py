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
        time.sleep(3)
        
        # Check if the page contains '您目前未登入本網站'
        content = page.content()
        is_logged_in = "您目前未登入本網站" not in content
        print(f"Login status: {'LOGGED IN' if is_logged_in else 'NOT LOGGED IN'}")
        
        # Take a screenshot to verify
        page.screenshot(path=os.path.join(script_dir, "check_status.png"))
        print("check_status.png saved.")
        
        browser.close()

if __name__ == "__main__":
    main()
