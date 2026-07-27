@echo off
chcp 65001 > nul
echo ==================================================================
echo 正在安裝 Playwright 與相關 Python 套件...
echo ==================================================================
pip install playwright pandas lxml bs4 openpyxl
if %ERRORLEVEL% neq 0 (
    echo.
    echo ❌ 安裝 Python 套件失敗！請檢查 Python/Pip 是否已加入系統環境變數。
    pause
    exit /b %ERRORLEVEL%
)

echo.
echo ==================================================================
echo 正在安裝 Playwright 瀏覽器核心 (Chromium)...
echo ==================================================================
playwright install chromium
if %ERRORLEVEL% neq 0 (
    echo.
    echo ❌ 安裝 Playwright 瀏覽器失敗！
    pause
    exit /b %ERRORLEVEL%
)

echo.
echo ==================================================================
echo 🎉 套件與瀏覽器安裝成功！您可以開始執行 save_session.py 了。
echo ==================================================================
pause
