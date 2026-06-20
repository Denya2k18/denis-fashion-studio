@echo off
echo === Denis Fashion Studio — Деплой ===
echo.

cd /d "C:\Users\GENGSHEE\Desktop\Denis-Fashion-Studio"

echo [1/2] Пуш в GitHub...
git push
if %errorlevel% neq 0 (
    echo Ошибка git push!
    pause
    exit /b %errorlevel%
)

echo.
echo [2/2] Деплой на Vercel...
vercel --prod --yes

echo.
echo === Готово! ===
echo https://denis-fashion-studio.vercel.app
pause
