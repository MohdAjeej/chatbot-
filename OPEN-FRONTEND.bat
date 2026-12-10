@echo off
echo.
echo ========================================
echo   Opening OJAS Chatbot Frontend
echo ========================================
echo.
echo Choose which frontend to open:
echo.
echo 1. Simple Test Interface (full screen chat)
echo 2. Chat Widget (floating button like real website)
echo.
choice /c 12 /n /m "Enter 1 or 2: "

if errorlevel 2 goto widget
if errorlevel 1 goto simple

:simple
echo.
echo Opening simple test interface...
start "" "%~dp0test-chatbot.html"
goto end

:widget
echo.
echo Opening chat widget test page...
start "" "%~dp0widget\Test Page.html"
goto end

:end
echo.
echo ========================================
echo Frontend opened in your browser!
echo ========================================
echo.
echo Backend is running at: http://localhost:3001
echo.
echo If you see connection errors:
echo - Make sure backend is running
echo - Double-click: backend-python\START-SERVER.bat
echo.
pause
