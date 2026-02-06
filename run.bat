@echo off
echo.
echo ========================================
echo Camera Management System - Startup
echo ========================================
echo.

REM Check if venv exists
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install requirements
echo.
echo Installing dependencies...
pip install -q -r requirements.txt

REM Check if FFmpeg is installed
ffmpeg -version >nul 2>&1
if errorlevel 1 (
    echo.
    echo WARNING: FFmpeg not found!
    echo Please install FFmpeg from: https://ffmpeg.org/download.html
    echo Or use: choco install ffmpeg
    echo.
)

REM Create recordings directory
if not exist recordings mkdir recordings

REM Run the application
echo.
echo ========================================
echo Starting Server...
echo ========================================
echo.
echo Application running at: http://localhost:8000
echo Default Admin: admin / admin123
echo.
echo Press Ctrl+C to stop the server
echo.

uvicorn main:app --reload --host 0.0.0.0 --port 8000
