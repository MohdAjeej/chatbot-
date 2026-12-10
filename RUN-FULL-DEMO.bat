@echo off
echo.
echo ========================================
echo   Starting Dental Chatbot Full Demo
echo ========================================
echo.
echo Step 1: Starting Backend Server...
echo.

cd /d "%~dp0\backend-python"

REM Start backend in a new window
start "Dental Chatbot Backend" cmd /k "python -m uvicorn app.main:app --reload --port 3001"

echo.
echo Waiting 5 seconds for backend to start...
timeout /t 5 /nobreak >nul

echo.
echo Step 2: Opening Test Page...
echo.

cd /d "%~dp0\widget"
start "" "Test Page.html"

echo.
echo ========================================
echo   Demo Started!
echo ========================================
echo.
echo Backend: http://localhost:3001
echo Frontend: Test Page opened in browser
echo.
echo Click the "Chat with us" button to test!
echo.
echo To stop the backend, close the backend window.
echo.
pause
