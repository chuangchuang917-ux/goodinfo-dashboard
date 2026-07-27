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
        
        # Find one of the select elements that appeared
        # We know Select 0 is not selSHEET, Select 1 is not selSHEET2, etc.
        # Actually, let's find select elements that have no id
        selects = page.locator("select").all()
        target_select = None
        for sel in selects:
            sel_id = sel.get_attribute("id")
            if sel_id is None:
                target_select = sel
                break
                
        if target_select:
            print("Found a target select. Finding its ancestors...")
            # Let's write a JS snippet to find the parent container div and return its HTML structure
            html = page.evaluate("""(sel) => {
                let parent = sel.parentElement;
                while (parent) {
                    if (parent.tagName === 'DIV' && parent.id) {
                        return { id: parent.id, className: parent.className, html: parent.innerHTML };
                    }
                    parent = parent.parentElement;
                }
                return null;
            }""", target_select.element_handle())
            
            if html:
                print(f"Parent Container ID: {html['id']}, Class: {html['className']}")
                # Save innerHTML to a text file to inspect
                with open(os.path.join(script_dir, "dialog_inner.html"), "w", encoding="utf-8") as f:
                    f.write(html['html'])
                print("dialog_inner.html saved.")
            else:
                print("No parent container div with ID found.")
        else:
            print("No select element without ID found.")
            
        browser.close()

if __name__ == "__main__":
    main()
