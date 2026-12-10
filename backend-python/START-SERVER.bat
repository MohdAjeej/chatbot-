@echo off
echo.
echo ========================================
echo   OJAS Chatbot Backend Server
echo ========================================
echo.
echo Starting server on http://localhost:3001
echo Press CTRL+C to stop the server
echo.

cd /d "%~dp0"
python -m uvicorn app.main:app --reload --port 3001

pause
