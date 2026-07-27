"""
精確刪除 Goodinfo 自訂欄位中的毛利成長率 4 個欄位
勾選 checkbox，然後點擊頂部的「刪除」按鈕。
之後新增「融資使用率」欄位。
"""
import sys, os, time
sys.stdout.reconfigure(encoding='utf-8')
from playwright.sync_api import sync_playwright

script_dir = os.path.dirname(os.path.abspath(__file__))
session_path = os.path.join(script_dir, "goodinfo_session.json")
setting_url = "https://goodinfo.tw/tw/PersonalSetting.asp?RPT_CAT=MY_FIELD"
group_name  = "陳喬泓選股"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    ctx = browser.new_context(storage_state=session_path,
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64)")
    page = ctx.new_page()
    page.set_viewport_size({"width": 1280, "height": 1024})
    
    # 監聽對話框，自動確認
    page.on("dialog", lambda d: (print(f"Dialog: {d.message}"), d.accept()))

    print(f"載入設定頁面: {setting_url}")
    page.goto(setting_url, wait_until="domcontentloaded", timeout=60000)
    time.sleep(5)

    # 點擊選取群組
    print(f"選擇群組 '{group_name}'...")
    page.locator(f"td:has-text('{group_name}')").first.click(force=True)
    page.wait_for_selector("#txtFieldList table", timeout=20000)
    time.sleep(3)

    # 找出所有包含「毛利成長率」或「毛利增減」的行
    rows = page.locator("#txtFieldList table tr").all()
    print(f"當前欄位總行數: {len(rows)}")
    
    to_delete_checkbox_ids = []
    for row in rows:
        text = row.inner_text().strip()
        if any(kw in text for kw in ["毛利成長率", "毛利增減", "gp_20", "毛利率增"]):
            # 找到這行裡面的 checkbox
            cb = row.locator("input[type='checkbox']")
            if cb.count() > 0:
                cb_id = cb.first.get_attribute("id")
                cb_val = cb.first.get_attribute("value")
                print(f"找到待刪除欄位: '{text[:50]}' (id={cb_id}, value={cb_val})")
                to_delete_checkbox_ids.append(cb_id)

    if to_delete_checkbox_ids:
        print(f"\n勾選這 {len(to_delete_checkbox_ids)} 個欄位的 Checkbox...")
        for cb_id in to_delete_checkbox_ids:
            # 點擊勾選
            page.locator(f"#{cb_id}").set_checked(True)
            time.sleep(0.5)

        # 點擊頂部的刪除按鈕 (onclick="DelMyField();")
        print("點擊頂部的 '刪除' 按鈕...")
        del_btn = page.locator("button[onclick='DelMyField();'], input[value='刪除']")
        if del_btn.count() > 0:
            del_btn.first.click(force=True)
            time.sleep(3)
            print("刪除指令已送出。")
        else:
            print("找不到刪除按鈕！")
    else:
        print("沒有找到需要刪除的毛利成長率欄位。")

    # 檢查刪除後的欄位數量
    rows_after = page.locator("#txtFieldList table tr").all()
    print(f"刪除後欄位總行數: {len(rows_after)}")

    # 新增「融資使用率」
    print("\n搜尋並新增 '融資使用率'...")
    page.locator("#btnFieldSearchItem").click(force=True)
    time.sleep(0.5)
    page.locator("#edtSearchMyFields").fill("融資使用率")
    page.locator("button:has-text('搜尋')").click(force=True)
    time.sleep(2.5)
    
    btns = page.locator("#txtFieldSearchList button").all()
    added = False
    for btn in btns:
        txt = btn.inner_text().strip()
        if "融資使用率" in txt:
            print(f"找到按鈕: '{txt}'，點擊新增...")
            btn.click(force=True)
            time.sleep(3)
            added = True
            break
            
    if not added:
        print("找不到融資使用率的按鈕！")

    # 最終截圖
    page.screenshot(path=os.path.join(script_dir, "after_delete_final.png"))
    print("已存檔截圖: after_delete_final.png")
    browser.close()
print("Done.")
