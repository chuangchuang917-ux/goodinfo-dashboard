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
        
        # Wait for 10 seconds to allow all AJAX scripts to complete
        print("Waiting 10 seconds for AJAX scripts...")
        time.sleep(10)
        
        # Check if the text "陳喬泓選股" exists on the page
        html_content = page.content()
        print(f"Is '陳喬泓選股' in HTML? {'YES' if '陳喬泓選股' in html_content else 'NO'}")
        print(f"Is '成長股' in HTML? {'YES' if '成長股' in html_content else 'NO'}")
        
        # Let's search all option tags on the page for the group names
        options = page.locator("option").all()
        print(f"Found {len(options)} options on the entire page.")
        for idx, opt in enumerate(options):
            text = opt.inner_text()
            val = opt.get_attribute("value")
            if "陳喬泓選股" in text or "成長股" in text or "自訂" in text or "MY_FIELD" in str(val):
                print(f"Matching Option {idx}: text='{text}', value='{val}'")
                
        # Take a screenshot to inspect
        page.screenshot(path=os.path.join(script_dir, "find_option.png"))
        print("find_option.png saved.")
        
        browser.close()

if __name__ == "__main__":
    main()
