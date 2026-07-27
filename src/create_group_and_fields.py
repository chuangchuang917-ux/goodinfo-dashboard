import os
import sys
import time
from playwright.sync_api import sync_playwright

def normalize(s):
    # Remove all spaces
    s = s.replace(" ", "").replace("　", "")
    # Convert full-width characters to standard half-width
    s = s.replace("（", "(").replace("）", ")")
    s = s.replace("％", "%")
    # Convert all dashes to standard hyphen
    for d in ["–", "—", "─", "──", "---"]:
        s = s.replace(d, "-")
    return s

def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        
    script_dir = os.path.dirname(os.path.abspath(__file__))
    session_path = os.path.join(script_dir, "goodinfo_session.json")
    setting_url = "https://goodinfo.tw/tw/PersonalSetting.asp?RPT_CAT=MY_FIELD"
    
    group_name = "陳喬泓選股"
    
    # ============================================================
    # 優化後的自訂欄位清單（共 34 欄）
    # 變更記錄：
    #   移除 4 欄：毛利成長率 前1/2/3年 + 本年度（壓縮為評分腳本計算）
    #   新增 7 欄：營業利益率、外資買賣超、投信買賣超、外資持股比、
    #              融資使用率、每股自由現金流量、應收帳款年成長率
    # ============================================================
    target_columns = [
        # === 基本資料 (5) ===
        "產業別", "股本(億)", "成交價", "成交張數", "成交價合計殖利率(%)",

        # === 獲利能力 (6) ===
        "毛利率(%)", "營業利益率(%)",  # 新增：本業獲利率
        "EPS(元)", "ROE(%)", "淨利率(%)", "現金流量比(%)",

        # === 估值 (3) ===
        "本益比(PER)", "股價淨值比(PBR)",

        # === 財務體質 (4) ===
        "速動比(%)", "存貨週轉率",
        "每股自由現金流量(元)",          # 新增：真實現金賺取能力
        "應收帳款年成長率(%)",           # 新增：應收帳款健康度

        # === 籌碼面 (4) ===
        "外資買賣超張數(張)",            # 新增：外資動向
        "投信買賣超張數(張)",            # 新增：投信動向
        "外資持股比(%)",                # 新增：外資總持倉
        "融資使用率",                   # 新增：散戶槓桿風險（Goodinfo按鈕不含%）

        # === 成長性：EPS (5) ===
        "EPS成長率(%)", "EPS成長率(%)-本年度", "EPS成長率(%)-前1年",
        "EPS成長率(%)-前2年", "EPS成長率(%)-前3年",

        # === 成長性：營收 (5) ===
        "累計月營收年增率(%)", "營收季成長率(%)", "單月營收年增率(%)", "單月營收年增率(%)-前1月",
        "營收成長率(%)-本年度",

        # === 成長性：多年營收 (2) ===
        "營收成長率(%)-前1年", "營收成長率(%)-前2年",
    ]

    # 搜尋詞對應（欄位名稱 → Goodinfo 搜尋框關鍵字）
    search_mapping = {
        # 基本資料
        "成交價合計殖利率(%)":    "成交價合計殖利率",
        # 獲利
        "營業利益率(%)":          "營業利益率",
        # 每股自由現金
        "每股自由現金流量(元)":   "自由現金",
        # 應收帳款
        "應收帳款年成長率(%)":    "應收帳款",
        # 籌碼
        "外資買賣超張數(張)":     "外資買賣超",
        "投信買賣超張數(張)":     "投信買賣超",
        "外資持股比(%)":          "外資持股",
        "融資使用率":             "融資使用率",
        # EPS 歷史（搜尋同一關鍵詞，靠 period 選項區分）
        "EPS成長率(%)-本年度":    "EPS成長率",
        "EPS成長率(%)-前1年":     "EPS成長率",
        "EPS成長率(%)-前2年":     "EPS成長率",
        "EPS成長率(%)-前3年":     "EPS成長率",
        # 月增歷史
        "單月營收年增率(%)-前1月": "單月營收年增率",
        # 營收歷史
        "營收成長率(%)-本年度":   "營收成長率",
        "營收成長率(%)-前1年":    "營收成長率",
        "營收成長率(%)-前2年":    "營收成長率",
    }

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            storage_state=session_path,
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = context.new_page()
        page.set_viewport_size({"width": 1280, "height": 1024})
        
        # Automatically accept dialogs (to close "already exists" alerts if they appear)
        page.on("dialog", lambda dialog: (print(f"Dialog encountered: {dialog.message}"), dialog.accept()))
        
        print(f"Loading settings page: {setting_url}")
        page.goto(setting_url, wait_until="domcontentloaded", timeout=60000)
        time.sleep(5) # Wait for initial page loads
        
        # 1. Check if group exists
        html_content = page.content()
        group_exists = group_name in html_content
        
        if not group_exists:
            print(f"Group '{group_name}' not found. Creating group...")
            # We mock the prompt to return the group name on creation
            page.on("dialog", lambda dialog: dialog.accept(group_name))
            page.locator("input[value='新增群組'], button:has-text('新增群組')").first.click(force=True)
            time.sleep(5) # Wait for group creation
            print(f"Group '{group_name}' created.")
            
        print(f"Selecting group '{group_name}'...")
        page.locator(f"td:has-text('{group_name}')").first.click(force=True)
        
        # Wait for the group columns list to finish loading
        print("Waiting for group columns list to load...")
        page.wait_for_selector("#txtFieldList table", timeout=25000)
        
        # Wait for the search category items to finish loading
        print("Waiting for search category items to load...")
        page.wait_for_selector("#txtFieldSelectItem:not(:has-text('資料載入中'))", timeout=25000)
        
        # 2. Add columns
        for idx, col in enumerate(target_columns):
            # Check if column is already in the list
            current_list_html = page.locator("#txtFieldList").inner_html()
            norm_col = normalize(col)
            norm_list = normalize(current_list_html)
            
            if col == "成交價合計殖利率(%)" and ("合計殖利率(%)" in current_list_html or "合計殖利率" in current_list_html):
                print(f"[{idx+1}/{len(target_columns)}] Column '{col}' (as 合計殖利率) already in list. Skipping.")
                continue
                
            if norm_col in norm_list:
                print(f"[{idx+1}/{len(target_columns)}] Column '{col}' already in list. Skipping.")
                continue
                
            # Determine search term
            search_term = search_mapping.get(col, col)
            print(f"[{idx+1}/{len(target_columns)}] Searching '{search_term}' to add '{col}'...")
            
            # Click "欄位搜尋" tab
            page.locator("#btnFieldSearchItem").click(force=True)
            # Wait for search input to be visible and editable
            page.wait_for_selector("#edtSearchMyFields", state="visible", timeout=10000)
            
            # Input column name in search bar
            page.locator("#edtSearchMyFields").fill(search_term)
            # Click "搜尋" button
            page.locator("button:has-text('搜尋')").click(force=True)
            time.sleep(2.5) # Wait for search results
            
            # Handle option dropdown selection for historical columns (containing dash)
            if "-" in col:
                parts = col.split("-")
                metric = parts[0]
                period = parts[1]
                metric_clean = metric.replace("(%)", "").replace("(元)", "")
                
                # Look for matching option element in search results
                option_locator = page.locator(f"#txtFieldSearchList option[value*='{metric_clean}'][value*='{period}']")
                if option_locator.count() > 0:
                    option_val = option_locator.first.get_attribute("value")
                    # Find parent select and select the option value
                    select_el = page.locator(f"#txtFieldSearchList select:has(option[value='{option_val}'])").first
                    select_el.select_option(option_val)
                    print(f"  Selected period option '{period}' for metric '{metric_clean}' (value: {option_val}).")
                    time.sleep(2)
                else:
                    print(f"  ⚠️ Warning: Option for metric '{metric_clean}' and period '{period}' not found.")
            else:
                # Handle standard button click
                buttons = page.locator("#txtFieldSearchList button").all()
                found_btn = None
                for btn in buttons:
                    btn_text = btn.inner_text().strip()
                    norm_btn = normalize(btn_text)
                    if norm_btn.startswith(norm_col):
                        found_btn = btn
                        break
                        
                if found_btn:
                    found_btn.click(force=True)
                    print(f"  Clicked '{found_btn.inner_text().strip()}' in search results.")
                    time.sleep(2) # Wait for it to be added
                else:
                    print(f"  ⚠️ Warning: Column '{col}' not found in search results.")
                
        # Take a final screenshot of the configured columns
        page.screenshot(path=os.path.join(script_dir, "configured_columns.png"))
        print("configured_columns.png saved.")
        
        browser.close()

if __name__ == "__main__":
    main()
