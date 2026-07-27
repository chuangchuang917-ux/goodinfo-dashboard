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
        
        # Click the link
        page.get_by_text("(自訂欄位)").first.click(force=True)
        time.sleep(3)
        
        # Let's search for buttons, inputs, or anchors that look like apply/confirm buttons
        inputs = page.locator("input").all()
        print(f"Found {len(inputs)} inputs:")
        for idx, inp in enumerate(inputs):
            inp_type = inp.get_attribute("type")
            val = inp.get_attribute("value")
            inp_id = inp.get_attribute("id")
            name = inp.get_attribute("name")
            onclick = inp.get_attribute("onclick")
            if val and inp_type in ["button", "submit", "click"]:
                print(f"  {idx}. type={inp_type}, value='{val}', id={inp_id}, name={name}, onclick='{onclick}'")
                
        buttons = page.locator("button").all()
        print(f"Found {len(buttons)} buttons:")
        for idx, btn in enumerate(buttons):
            text = btn.inner_text()
            btn_id = btn.get_attribute("id")
            onclick = btn.get_attribute("onclick")
            print(f"  {idx}. text='{text}', id={btn_id}, onclick='{onclick}'")
            
        browser.close()

if __name__ == "__main__":
    main()
