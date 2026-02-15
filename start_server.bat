@echo off
echo ========================================
echo   Omi Executive Assistant Server
echo ========================================
echo.
echo Starting FastAPI server on port 8000...
echo.
echo After server starts:
echo 1. Open NEW terminal
echo 2. Run: ngrok http 8000
echo 3. Copy the ngrok HTTPS URL
echo 4. Configure Omi webhook with that URL
echo.
echo ========================================
echo.

python main.py
