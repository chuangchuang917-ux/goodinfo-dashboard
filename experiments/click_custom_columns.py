import os
import time
from playwright.sync_api import sync_playwright

def main():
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
        page.set_viewport_size({"width": 1280, "height": 1024})
        
        print("Navigating to user_url...")
        page.goto(user_url, wait_until="domcontentloaded", timeout=60000)
        time.sleep(3)
        
        print("Clicking '(自訂欄位)'...")
        try:
            # Find the link containing "(自訂欄位)" and click it
            custom_link = page.get_by_text("(自訂欄位)")
            print(f"Found link count: {custom_link.count()}")
            if custom_link.count() > 0:
                custom_link.first.click()
                print("Clicked '(自訂欄位)' link.")
                time.sleep(5) # Wait for page reaction
                
                # Take screenshot
                screenshot_path = os.path.join(script_dir, "after_click.png")
                page.screenshot(path=screenshot_path)
                print(f"after_click.png saved to {screenshot_path}")
                
                # Print active select options or state
                selects = page.locator("select").all()
                print(f"Found {len(selects)} select elements after click:")
                for idx, sel in enumerate(selects):
                    sel_id = sel.get_attribute("id")
                    name = sel.get_attribute("name")
                    print(f"  {idx}. id={sel_id}, name={name}")
                    
                    # Print selected option
                    selected_text = sel.locator("option[selected]").inner_text() if sel.locator("option[selected]").count() > 0 else "None"
                    print(f"     Selected option text: {selected_text}")
            else:
                print("Could not find '(自訂欄位)' link.")
        except Exception as e:
            print(f"Error during click: {e}")
            
        browser.close()

if __name__ == "__main__":
    main()
