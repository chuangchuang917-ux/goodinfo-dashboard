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
        
        # Intercept AJAX responses
        def handle_response(response):
            url = response.url
            if "PersonalSetting2.asp" in url:
                try:
                    text = response.text()
                    print(f"\n[AJAX Response] URL: {url}")
                    print(f"Content:\n{text}\n")
                except Exception as e:
                    print(f"Error reading response for {url}: {e}")
                    
        page.on("response", handle_response)
        
        print(f"Loading page: {setting_url}")
        page.goto(setting_url, wait_until="domcontentloaded", timeout=60000)
        
        # Wait 10 seconds for AJAX calls to complete
        time.sleep(10)
        
        page.screenshot(path=os.path.join(script_dir, "setting_ajax_result.png"))
        print("setting_ajax_result.png saved.")
        
        browser.close()

if __name__ == "__main__":
    main()
