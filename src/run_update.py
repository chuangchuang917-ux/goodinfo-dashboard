"""
台股選股一鍵更新腳本 v2
自動下載 Goodinfo 全量數據 → 評分 → 重建儀表板
使用 os.system 確保完全同步執行，不有 subprocess 提前返回問題
"""
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')

script_dir = os.path.dirname(os.path.abspath(__file__))
workspace_dir = os.path.dirname(script_dir)

print("=" * 60)
print("🚀 Step 1/3 - 下載 Goodinfo 全量報表...")
print("=" * 60)
rc = os.system(f'python "{script_dir}\\goodinfo_download.py"')
if rc != 0:
    print(f"❌ 下載失敗 (exit code {rc})！")
    sys.exit(1)

xls_path = os.path.join(workspace_dir, "Report.xls")
file_size = os.path.getsize(xls_path)
if file_size < 1_000_000:
    print(f"❌ 下載的報表只有 {file_size/1024:.1f} KB，未達全量。停止。")
    sys.exit(1)

print(f"✅ 報表下載成功：{file_size/1024/1024:.2f} MB")
print()
print("=" * 60)
print("📊 Step 2/3 - 計算五維度評分...")
print("=" * 60)
rc = os.system(f'python "{script_dir}\\score_stocks.py"')
if rc != 0:
    print(f"❌ 評分失敗 (exit code {rc})！")
    sys.exit(1)

print()
print("=" * 60)
print("🖥️  Step 3/3 - 重建儀表板網頁...")
print("=" * 60)
rc = os.system(f'python "{script_dir}\\build_dashboard.py"')
if rc != 0:
    print(f"❌ 儀表板重建失敗 (exit code {rc})！")
    sys.exit(1)

print()
print("=" * 60)
print("🎉 全部完成！請重新整理 http://localhost:8000/stock_dashboard.html")
print("=" * 60)
