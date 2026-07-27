"""
goodinfo_crawler 本地自動化 API 服務器 (Unicode 相容版)
=================================================
提供靜態 Web 儀表板服務，並提供 /api/crawl 介面
"""

import sys
import os
import json
import subprocess
import threading
from http.server import HTTPServer, SimpleHTTPRequestHandler

# 防止 Windows cp950 編碼異常
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WORKSPACE_DIR = os.path.dirname(BASE_DIR)
PORT = 8000

is_crawling = False
crawl_status_message = "閒置中"

class DashboardRequestHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=WORKSPACE_DIR, **kwargs)

    def do_POST(self):
        global is_crawling, crawl_status_message
        if self.path == '/api/crawl':
            if is_crawling:
                self.send_json_response({'status': 'busy', 'message': crawl_status_message})
                return

            threading.Thread(target=run_full_update_pipeline).start()
            self.send_json_response({'status': 'started', 'message': '🚀 爬蟲與數據更新任務已啟動！'})

        elif self.path == '/api/crawl_status':
            self.send_json_response({
                'is_crawling': is_crawling,
                'message': crawl_status_message
            })

        else:
            self.send_error(404, "Endpoint not found")

    def send_json_response(self, data):
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))

def run_full_update_pipeline():
    global is_crawling, crawl_status_message
    is_crawling = True
    try:
        crawl_status_message = "1/3 正在啟動 Playwright 下載 Goodinfo 報表..."
        print(f"\n[API] 🚀 步驟 1: {crawl_status_message}")
        p1 = subprocess.run([sys.executable, os.path.join(BASE_DIR, "goodinfo_download.py")], cwd=WORKSPACE_DIR, capture_output=True, text=True, encoding='utf-8')
        
        if p1.returncode != 0:
            print(f"[API] ⚠️ 下載腳本輸出: {p1.stdout}\n錯誤: {p1.stderr}")
            crawl_status_message = "❌ 下載失敗，請檢查網路或 Session"
            is_crawling = False
            return

        crawl_status_message = "2/3 正在執行五維度選股評分模型..."
        print(f"[API] 🚀 步驟 2: {crawl_status_message}")
        p2 = subprocess.run([sys.executable, os.path.join(BASE_DIR, "score_stocks.py")], cwd=WORKSPACE_DIR, capture_output=True, text=True, encoding='utf-8')

        crawl_status_message = "3/3 正在生成最新 HTML 儀表板..."
        print(f"[API] 🚀 步驟 3: {crawl_status_message}")
        p3 = subprocess.run([sys.executable, os.path.join(BASE_DIR, "build_dashboard.py")], cwd=WORKSPACE_DIR, capture_output=True, text=True, encoding='utf-8')

        crawl_status_message = "✅ 數據與儀表板更新完成！"
        print("[API] 🎉 更新成功完成！")

    except Exception as e:
        crawl_status_message = f"❌ 執行發生例外錯誤: {str(e)}"
        print(f"[API] ❌ 錯誤: {e}")
    finally:
        is_crawling = False

def main():
    print("==================================================================")
    print(f"🚀 Goodinfo 本地選股儀表板 API 服務器已啟動")
    print(f"🔗 開啟網址: http://localhost:{PORT}/stock_dashboard.html")
    print("⚡ 儀表板已整合一鍵線上自動爬蟲更新功能 (自動呼叫 Goodinfo 爬蟲)")
    print("==================================================================")
    server = HTTPServer(('0.0.0.0', PORT), DashboardRequestHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 服務器已停止")

if __name__ == '__main__':
    main()
