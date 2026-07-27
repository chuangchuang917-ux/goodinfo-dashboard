import os
import sys
from playwright.sync_api import sync_playwright

def main():
    # Set console encoding to UTF-8 to prevent garbled text
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
        
    script_dir = os.path.dirname(os.path.abspath(__file__))
    session_path = os.path.join(script_dir, "goodinfo_session.json")

    print("==================================================================")
    print("🚀 啟動 Goodinfo 手動登入與 Session 儲存工具")
    print("==================================================================")
    print("說明：")
    print("1. 程式將開啟一個 Chromium 瀏覽器視窗。")
    print("2. 請在該視窗中手動進行登入。")
    print("3. 登入成功後，請切換至您所設定的自訂篩選報表頁面。")
    print("4. 完成上述操作後，回到此終端機視窗，按下 [Enter] 鍵繼續。")
    print("==================================================================")

    with sync_playwright() as p:
        # Launch headed browser so user can interact with it
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        
        # Navigate to Goodinfo homepage using domcontentloaded to bypass slow third-party ads loading
        page.goto("https://goodinfo.tw/tw/index.asp", wait_until="domcontentloaded", timeout=60000)
        
        input("\n👉 完成登入與頁面導航後，請在此按 [Enter] 鍵儲存 Session 狀態並關閉瀏覽器...")
        
        # Save storage state (cookies, local storage, etc.)
        context.storage_state(path=session_path)
        print(f"\n✅ 成功將登入狀態與 Cookie 儲存至:\n   {session_path}")
        
        # Save the final URL navigated by the user
        final_url = page.url
        config_path = os.path.join(script_dir, "goodinfo_config.json")
        import json
        with open(config_path, "w", encoding="utf-8") as f:
            json.dump({"target_url": final_url}, f, indent=4)
        print(f"🔗 偵測並已儲存您最後停留的網址：\n   {final_url}")
        print(f"💾 網址已寫入至: {config_path}")
        
        browser.close()

if __name__ == "__main__":
    main()
