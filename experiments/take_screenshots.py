import os
import time
from playwright.sync_api import sync_playwright

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    session_path = os.path.join(script_dir, "goodinfo_session.json")
    
    user_url = "https://goodinfo.tw/tw/StockList.asp?MARKET_CAT=%E7%86%B1%E9%96%80%E6%8E%92%E8%A1%8C&INDUSTRY_CAT=%E6%88%90%E4%BA%A4%E5%83%B9+%28%E9%AB%98%E2%86%92%E4%BD%8E%29%40%40%E6%88%90%E4%BA%A4%E5%83%B9%40%40%E7%94%B1%E9%AB%98%E2%86%92%E4%BD%8E"
    custom_url = "https://goodinfo.tw/tw/StockList.asp?MARKET_CAT=%E8%87%AA%E8%A8%8A%E7%AF%A5%E9%81%B8&INDUSTRY_CAT=%E8%87%AA%E8%A8%8A%E7%AF%A5%E9%81%B8"
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            storage_state=session_path,
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = context.new_page()
        page.set_viewport_size({"width": 1280, "height": 1024})
        
        print("Navigating to user_url...")
        page.goto(user_url, wait_until="domcontentloaded", timeout=60000)
        time.sleep(3)
        page.screenshot(path=os.path.join(script_dir, "user_url.png"))
        print("user_url.png saved.")
        
        print("Navigating to custom_url...")
        page.goto(custom_url, wait_until="domcontentloaded", timeout=60000)
        time.sleep(3)
        page.screenshot(path=os.path.join(script_dir, "custom_url.png"))
        print("custom_url.png saved.")
        
        browser.close()

if __name__ == "__main__":
    main()
