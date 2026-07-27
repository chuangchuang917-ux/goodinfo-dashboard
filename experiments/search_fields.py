"""
搜尋 Goodinfo 自訂欄位中可用的新欄位名稱
"""
import sys, os, time
sys.stdout.reconfigure(encoding='utf-8')
from playwright.sync_api import sync_playwright

script_dir = os.path.dirname(os.path.abspath(__file__))
session_path = os.path.join(script_dir, "goodinfo_session.json")
setting_url = "https://goodinfo.tw/tw/PersonalSetting.asp?RPT_CAT=MY_FIELD"

search_terms = [
    "負債比率", "營業利益率", "外資", "投信", "52週", "年度最高",
    "融資使用率", "外資持股", "自由現金", "應收帳款週轉"
]

results = {}

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(
        storage_state=session_path,
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
    )
    page = context.new_page()
    page.set_viewport_size({"width": 1280, "height": 1024})
    page.on("dialog", lambda d: d.accept())

    print(f"Loading settings page...")
    page.goto(setting_url, wait_until="domcontentloaded", timeout=60000)
    time.sleep(5)

    # Click group
    try:
        page.locator("td:has-text('陳喬泓選股')").first.click(force=True)
        time.sleep(3)
    except:
        print("Group not found, continuing anyway")

    for term in search_terms:
        print(f"\n=== Searching: '{term}' ===")
        try:
            page.locator("#btnFieldSearchItem").click(force=True)
            time.sleep(1)
            page.locator("#edtSearchMyFields").fill(term)
            page.locator("button:has-text('搜尋')").click(force=True)
            time.sleep(2.5)

            # Collect buttons
            btns = page.locator("#txtFieldSearchList button").all()
            btn_texts = [b.inner_text().strip() for b in btns]

            # Collect options (for period-specific fields)
            opts = page.locator("#txtFieldSearchList option").all()
            opt_texts = [o.inner_text().strip() for o in opts]

            found = btn_texts + opt_texts
            found = [f for f in found if f and '=' not in f and '選項' not in f]
            results[term] = found[:20]
            for f in found[:20]:
                print(f"  {f}")
        except Exception as e:
            print(f"  Error: {e}")
            results[term] = []

    browser.close()

print("\n\n=== SUMMARY ===")
for term, found in results.items():
    print(f"[{term}]: {len(found)} results -> {found[:5]}")
