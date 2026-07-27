"""
即時搜尋 Goodinfo 個人設定中的欄位名稱（使用新 session）
"""
import sys, os, time, json
sys.stdout.reconfigure(encoding='utf-8')
from playwright.sync_api import sync_playwright

script_dir = os.path.dirname(os.path.abspath(__file__))
session_path = os.path.join(script_dir, "goodinfo_session.json")
setting_url = "https://goodinfo.tw/tw/PersonalSetting.asp?RPT_CAT=MY_FIELD"

# 要搜尋的關鍵詞 -> 要找的欄位
SEARCHES = [
    "負債比率",
    "營業利益率",
    "外資買賣超",
    "投信買賣超",
    "外資持股",
    "52週",
    "融資",
    "自由現金",
    "應收帳款",
]

all_results = {}

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(
        storage_state=session_path,
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
    page = context.new_page()
    page.set_viewport_size({"width": 1280, "height": 1024})
    page.on("dialog", lambda d: d.accept())

    print("Loading personal settings page...")
    page.goto(setting_url, wait_until="domcontentloaded", timeout=60000)
    time.sleep(5)

    # Check login
    content = page.content()
    if "未登入" in content:
        print("ERROR: Not logged in!")
        browser.close()
        sys.exit(1)
    print("Login confirmed.")

    # Click the '陳喬泓選股' group to activate it
    try:
        page.locator("td:has-text('陳喬泓選股')").first.click(force=True)
        time.sleep(3)
        page.wait_for_selector("#txtFieldList table", timeout=15000)
        print("Group '陳喬泓選股' selected.")
    except Exception as e:
        print(f"Group click failed: {e}, continuing anyway")

    # Wait for search panel
    try:
        page.wait_for_selector("#edtSearchMyFields", timeout=15000)
    except Exception as e:
        print(f"Search input not found: {e}")

    for term in SEARCHES:
        print(f"\n--- Searching: '{term}' ---")
        try:
            # Click 欄位搜尋 tab
            page.locator("#btnFieldSearchItem").click(force=True)
            time.sleep(0.5)

            inp = page.locator("#edtSearchMyFields")
            inp.fill("")
            inp.fill(term)
            page.locator("button:has-text('搜尋')").click(force=True)
            time.sleep(2.5)

            results = []

            # Collect button texts (simple fields)
            btns = page.locator("#txtFieldSearchList button").all()
            for btn in btns:
                txt = btn.inner_text().strip()
                if txt:
                    results.append(("button", txt))

            # Collect select options (period-specific fields)
            selects = page.locator("#txtFieldSearchList select").all()
            for sel in selects:
                opts = sel.locator("option").all()
                for opt in opts:
                    txt = opt.inner_text().strip()
                    val = opt.get_attribute("value") or ""
                    if txt and "選項" not in txt and "════" not in txt and "────" not in txt:
                        results.append(("option", f"{txt}  [val={val[:60]}]"))

            all_results[term] = results
            if results:
                for rtype, rtxt in results[:15]:
                    print(f"  [{rtype}] {rtxt}")
            else:
                print("  (no results)")

        except Exception as e:
            print(f"  ERROR: {e}")
            all_results[term] = []

    browser.close()

# Save results to JSON
out_path = os.path.join(script_dir, "field_search_results.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(all_results, f, ensure_ascii=False, indent=2)
print(f"\n\nResults saved to: {out_path}")

print("\n\n========== SUMMARY ==========")
for term, results in all_results.items():
    btns = [r[1] for r in results if r[0] == "button"]
    opts = [r[1] for r in results if r[0] == "option"]
    print(f"\n[{term}]")
    if btns:
        print(f"  Buttons: {btns[:5]}")
    if opts:
        print(f"  Options (first 5): {opts[:5]}")
    if not btns and not opts:
        print("  No matches found.")
