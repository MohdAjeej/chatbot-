@echo off
echo.
echo ========================================
echo   OJAS Chatbot - Complete Startup
echo ========================================
echo.

REM Start the backend server in a new window
echo [1/2] Starting Backend Server...
cd /d "%~dp0backend-python"
start "OJAS Backend Server" cmd /k "python -m uvicorn app.main:app --reload --port 3001"

REM Wait a moment for server to start
timeout /t 5 /nobreak > nul

REM Open the test interface
echo [2/2] Opening Test Interface...
cd /d "%~dp0"
start "" "test-chatbot.html"

echo.
echo ========================================
echo   Chatbot Started Successfully!
echo ========================================
echo.
echo Backend: http://localhost:3001
echo Frontend: test-chatbot.html (opened in browser)
echo.
echo To stop: Close the "OJAS Backend Server" window
echo.
pause
