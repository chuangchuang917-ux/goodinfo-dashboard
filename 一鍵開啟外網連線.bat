@echo off
chcp 65001 >nul
title Goodinfo 本地服務與 Cloudflare 外網 Tunnel 啟動器
echo ==================================================================
echo 🚀 正在啟動 Goodinfo 本地 API 服務器 (Port 8000)...
echo ==================================================================
echo.

start "Goodinfo 本地服務器" cmd /k "chcp 65001 >nul && python src/run_server.py"

timeout /t 3 >nul

echo ==================================================================
echo 🌐 正在透過 Cloudflare Tunnel 建立免費加密外網連線...
echo 📱 稍後畫面出現 https://xxxx.trycloudflare.com 時，即可用手機開啟！
echo ==================================================================
echo.

cloudflared tunnel --url http://localhost:8000

pause
