"""
精確刪除 Goodinfo 自訂欄位中的毛利成長率 4 個欄位
並新增融資使用率
"""
import sys, os, time
sys.stdout.reconfigure(encoding='utf-8')
from playwright.sync_api import sync_playwright

script_dir = os.path.dirname(os.path.abspath(__file__))
session_path = os.path.join(script_dir, "goodinfo_session.json")
setting_url = "https://goodinfo.tw/tw/PersonalSetting.asp?RPT_CAT=MY_FIELD"
group_name  = "陳喬泓選股"

COLS_TO_DELETE = ["毛利成長率"]

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)  # headful to debug
    ctx = browser.new_context(storage_state=session_path,
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64)")
    page = ctx.new_page()
    page.set_viewport_size({"width": 1280, "height": 1024})
    page.on("dialog", lambda d: (print(f"Dialog: {d.message[:80]}"), d.accept()))

    page.goto(setting_url, wait_until="domcontentloaded", timeout=60000)
    time.sleep(5)

    page.locator(f"td:has-text('{group_name}')").first.click(force=True)
    page.wait_for_selector("#txtFieldList table", timeout=20000)
    time.sleep(3)
    print(f"Group selected. Getting HTML structure of first few rows...")
    
    # Print the actual HTML of the first few field rows to understand structure
    rows = page.locator("#txtFieldList table tr").all()
    print(f"Total rows: {len(rows)}")
    
    for i, row in enumerate(rows[:5]):
        html = row.inner_html()
        print(f"\nRow {i}:")
        print(html[:300])
    
    # Try to find and click the delete link for 毛利成長率 rows
    deleted = 0
    for attempt in range(6):  # try up to 6 times (4 deletions + buffer)
        rows = page.locator("#txtFieldList table tr").all()
        found = False
        for row in rows:
            txt = row.inner_text()
            if "毛利成長率" in txt:
                found = True
                print(f"\nFound: {txt[:60].strip()}")
                # Get all links/buttons in this row
                links = row.locator("a, button").all()
                print(f"  Links count: {len(links)}")
                for j, lnk in enumerate(links):
                    lnk_txt = lnk.inner_text().strip()
                    lnk_html = lnk.get_attribute("onclick") or ""
                    print(f"  Link[{j}]: '{lnk_txt}' onclick={lnk_html[:60]}")
                # Click first link (should be delete)
                if links:
                    links[0].click(force=True)
                    time.sleep(2)
                    deleted += 1
                    print(f"  → Clicked link[0]")
                break
        if not found:
            print("No more 毛利成長率 rows found.")
            break

    print(f"\nDeleted: {deleted}")
    rows_after = page.locator("#txtFieldList table tr").all()
    print(f"Rows after: {len(rows_after)}")

    # Now add 融資使用率
    if deleted >= 4:
        print("\nAdding 融資使用率...")
        page.locator("#btnFieldSearchItem").click(force=True)
        time.sleep(0.5)
        page.locator("#edtSearchMyFields").fill("融資使用率")
        page.locator("button:has-text('搜尋')").click(force=True)
        time.sleep(2.5)
        btns = page.locator("#txtFieldSearchList button").all()
        for btn in btns:
            txt = btn.inner_text().strip()
            if "融資使用率" in txt:
                btn.click(force=True)
                print(f"  Added: {txt}")
                time.sleep(2)
                break

    page.screenshot(path=os.path.join(script_dir, "after_delete2.png"))
    browser.close()
print("Done.")
