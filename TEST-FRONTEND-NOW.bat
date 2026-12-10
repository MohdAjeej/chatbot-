@echo off
echo.
echo ========================================
echo   Quick Frontend Test
echo ========================================
echo.
echo This will open the chat widget test page.
echo Make sure the backend is already running!
echo.
echo Backend should be running at:
echo http://localhost:3001
echo.
echo Press any key to open test page...
pause >nul

cd /d "%~dp0\widget"
start "" "Test Page.html"

echo.
echo ========================================
echo Test page opened in your browser!
echo.
echo If backend is NOT running, start it with:
echo backend-python\START-SERVER.bat
echo ========================================
echo.
pause
