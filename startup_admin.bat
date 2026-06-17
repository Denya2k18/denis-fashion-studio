@echo off
chcp 65001 >nul
cd /d "C:\Users\GENGSHEE\Desktop\WORK\Marketing\Gennady-Portfolio"

echo ========================================
echo   Denis Fashion Studio — Admin Server
echo   URL:  http://localhost:5050
echo   Admin: http://localhost:5050/admin.html
echo ========================================
echo.

python admin_server.py
pause
