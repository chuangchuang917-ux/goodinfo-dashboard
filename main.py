import os
import sys
import subprocess

# 強制在 Windows 控制台輸出使用 UTF-8
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(BASE_DIR, 'src')

def run_script(script_name):
    script_path = os.path.join(SRC_DIR, script_name)
    if not os.path.exists(script_path):
        script_path = os.path.join(BASE_DIR, script_name)
        
    print(f"\n[+] 執行步驟: {script_name}...")
    result = subprocess.run([sys.executable, script_path], cwd=BASE_DIR)
    if result.returncode != 0:
        print(f"[!] 步驟 {script_name} 執行失敗 (Exit code: {result.returncode})")
        sys.exit(result.returncode)

def main():
    print("==========================================")
    print("Goodinfo 股市爬蟲與報表自動更新 Pipeline")
    print("==========================================")
    
    # 步驟 1: 匯入/更新 Chrome Session Cookie
    run_script('import_chrome_cookies.py')
    
    # 步驟 2: 執行自動化爬蟲下載最新 Excel 報表
    run_script('goodinfo_download.py')
    
    # 步驟 3: 計算個股綜合評分
    run_script('score_stocks.py')
    
    # 步驟 4: 重新構建 HTML Dashboard
    run_script('build_dashboard.py')
    
    print("\n[OK] 所有作業已順利完成！最新報表與儀表板已更新。")

if __name__ == '__main__':
    main()
