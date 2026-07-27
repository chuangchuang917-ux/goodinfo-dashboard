@echo off
chcp 65001 >nul
title Goodinfo 自動化儀表板與爬蟲服務
echo ==================================================================
echo 🚀 正在啟動 Goodinfo 本地選股儀表板 API 服務器...
echo ==================================================================
echo.
start "" "http://localhost:8000/stock_dashboard.html"
python src/run_server.py
pause
