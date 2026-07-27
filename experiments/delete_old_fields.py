"""
從 Goodinfo 個人設定刪除指定欄位（已超過40欄上限）
刪除：毛利成長率(%) 本年度、前1年、前2年、前3年（共 4 欄）
再新增：融資使用率（確認已點但被拒的欄位）
"""
import sys, os, time
sys.stdout.reconfigure(encoding='utf-8')
from playwright.sync_api import sync_playwright

script_dir = os.path.dirname(os.path.abspath(__file__))
session_path = os.path.join(script_dir, "goodinfo_session.json")
setting_url = "https://goodinfo.tw/tw/PersonalSetting.asp?RPT_CAT=MY_FIELD"
group_name  = "陳喬泓選股"

# 要刪除的欄位關鍵詞（部分匹配）
COLS_TO_DELETE = [
    "毛利增減",      # 匹配 "毛利成長率(%)-" 系列
    "毛利成長率",
]

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    ctx = browser.new_context(storage_state=session_path,
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64)")
    page = ctx.new_page()
    page.set_viewport_size({"width": 1280, "height": 1024})
    page.on("dialog", lambda d: (print(f"Dialog: {d.message[:80]}"), d.accept()))

    page.goto(setting_url, wait_until="domcontentloaded", timeout=60000)
    time.sleep(5)

    # 確認登入
    if "未登入" in page.content():
        print("ERROR: not logged in"); browser.close(); sys.exit(1)
    print("Logged in ✓")

    # 選擇群組
    page.locator(f"td:has-text('{group_name}')").first.click(force=True)
    page.wait_for_selector("#txtFieldList table", timeout=20000)
    time.sleep(3)
    print(f"Group '{group_name}' selected ✓")

    # 讀取當前欄位清單（每一行是一個欄位的 tr）
    rows_before = page.locator("#txtFieldList table tr").all()
    print(f"目前欄位數：{len(rows_before)}")
    
    for row in rows_before:
        txt = row.inner_text()
        print(f"  欄位: {txt[:60].strip()}")

    print("\n=== 開始刪除毛利成長率相關欄位 ===")
    deleted = 0
    rows = page.locator("#txtFieldList table tr").all()
    for row in rows:
        txt = row.inner_text().strip()
        should_delete = any(kw in txt for kw in ["毛利增減", "毛利成長", "gp_20", "毛利率增"])
        if should_delete:
            print(f"  刪除: {txt[:60]}")
            try:
                # 找到刪除按鈕 (通常是紅色的 ✕ 或 delete 按鈕)
                del_btn = row.locator("button, a, span").filter(has_text=lambda t: "刪" in t or "×" in t or "✕" in t).first
                if del_btn.count() == 0:
                    # 嘗試最後一個按鈕
                    all_btns = row.locator("button, a[onclick]").all()
                    if all_btns:
                        all_btns[-1].click(force=True)
                        time.sleep(1.5)
                        deleted += 1
                        print("    → 已點擊刪除按鈕")
                else:
                    del_btn.click(force=True)
                    time.sleep(1.5)
                    deleted += 1
                    print("    → 刪除成功")
            except Exception as e:
                print(f"    → 刪除失敗: {e}")

    print(f"\n刪除了 {deleted} 個欄位")
    
    # 截圖確認
    rows_after = page.locator("#txtFieldList table tr").all()
    print(f"刪除後欄位數：{len(rows_after)}")

    # 若成功刪除，再嘗試新增融資使用率
    if deleted > 0:
        print("\n=== 嘗試新增融資使用率 ===")
        page.locator("#btnFieldSearchItem").click(force=True)
        time.sleep(0.5)
        page.locator("#edtSearchMyFields").fill("融資使用率")
        page.locator("button:has-text('搜尋')").click(force=True)
        time.sleep(2.5)
        btns = page.locator("#txtFieldSearchList button").all()
        for btn in btns:
            txt = btn.inner_text().strip()
            if "融資使用率" in txt and "融資券" in txt:
                print(f"  點擊: {txt}")
                btn.click(force=True)
                time.sleep(2)
                break

    page.screenshot(path=os.path.join(script_dir, "after_delete.png"))
    print("\n截圖已存：after_delete.png")
    browser.close()
