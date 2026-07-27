import os
import sys
import time
from playwright.sync_api import sync_playwright

def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        
    script_dir = os.path.dirname(os.path.abspath(__file__))
    session_path = os.path.join(script_dir, "goodinfo_session.json")
    custom_url = "https://goodinfo.tw/tw/StockList.asp?MARKET_CAT=%E8%87%AA%E8%A8%8A%E7%AF%A5%E9%81%B8&INDUSTRY_CAT=%E8%87%AA%E8%A8%8A%E7%AF%A5%E9%81%B8"

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            storage_state=session_path,
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = context.new_page()
        page.set_viewport_size({"width": 1280, "height": 1024})
        
        print(f"Loading page: {custom_url}")
        page.goto(custom_url, wait_until="domcontentloaded", timeout=60000)
        time.sleep(3)
        
        # 1. Print checked checkboxes in the criteria checklist
        # Criteria checkboxes usually have type="checkbox"
        checkboxes = page.locator("input[type='checkbox']").all()
        checked_count = 0
        print(f"Total checkboxes found: {len(checkboxes)}")
        for idx, cb in enumerate(checkboxes):
            is_checked = cb.is_checked()
            if is_checked:
                checked_count += 1
                parent_text = cb.evaluate("el => el.parentElement.innerText.strip()")
                print(f"  Checked: {parent_text}")
        print(f"Total checked checkboxes: {checked_count}")
        
        # 2. Find and click "開始篩選" (Start Filter) button
        # Usually it's an input of type="button" or similar with value "開始篩選" or has text "開始篩選"
        btn = page.locator("input[value='開始篩選'], button:has-text('開始篩選'), a:has-text('開始篩選')")
        print(f"Found '開始篩選' buttons count: {btn.count()}")
        if btn.count() > 0:
            print("Clicking '開始篩選'...")
            btn.first.click(force=True)
            time.sleep(5) # Wait for table to load
            
            # Take screenshot of the result
            page.screenshot(path=os.path.join(script_dir, "after_start_filter.png"))
            print("after_start_filter.png saved.")
            
            # Print table row count and headers
            rows = page.locator("table#tblStockList tbody tr").count()
            print(f"Table row count: {rows}")
            
            th_elements = page.locator("table#tblStockList thead tr th").all()
            if th_elements:
                headers = [th.inner_text().strip() for th in th_elements]
                print(f"Found {len(headers)} table headers:")
                print(", ".join(headers))
        else:
            print("Could not find '開始篩選' button.")
            
        browser.close()

if __name__ == "__main__":
    main()
