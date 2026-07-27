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
        page.set_viewport_size({"width": 1280, "height": 1024})
        
        print(f"Loading page: {setting_url}")
        page.goto(setting_url, wait_until="domcontentloaded", timeout=60000)
        time.sleep(3)
        
        page.screenshot(path=os.path.join(script_dir, "personal_setting.png"))
        print("personal_setting.png saved.")
        
        # Save HTML
        html_content = page.content()
        with open(os.path.join(script_dir, "personal_setting.html"), "w", encoding="utf-8") as f:
            f.write(html_content)
        print("personal_setting.html saved.")
        
        browser.close()

if __name__ == "__main__":
    main()
