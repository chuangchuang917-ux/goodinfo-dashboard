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
        
        # Intercept and print AJAX requests/responses
        def handle_response(response):
            if "PersonalSetting2.asp" in response.url:
                try:
                    text = response.text()
                    print(f"\n[AJAX Response] URL: {response.url}")
                    print(f"Post data: {response.request.post_data}")
                    print(f"Content:\n{text}\n")
                except Exception as e:
                    print(f"Error reading response: {e}")
                    
        page.on("response", handle_response)
        
        # Dismiss any dialogs
        page.on("dialog", lambda dialog: (print(f"Dialog: {dialog.message}"), dialog.accept()))
        
        print("Loading page...")
        page.goto(setting_url, wait_until="domcontentloaded", timeout=60000)
        time.sleep(5)
        
        print("\nSelecting group '陳喬泓選股'...")
        page.locator("td:has-text('陳喬泓選股')").first.click(force=True)
        time.sleep(3)
        
        print("\nSearching '產業別'...")
        page.locator("#btnFieldSearchItem").click(force=True)
        page.locator("#edtSearchMyFields").fill("產業別")
        page.locator("button:has-text('搜尋')").click(force=True)
        time.sleep(3)
        
        print("\nClicking '產業別' button in results...")
        btn = page.locator("#txtFieldSearchList button:has-text('產業別')").first
        btn.click(force=True)
        time.sleep(5)
        
        page.screenshot(path=os.path.join(script_dir, "debug_add_result.png"))
        print("debug_add_result.png saved.")
        
        browser.close()

if __name__ == "__main__":
    main()
