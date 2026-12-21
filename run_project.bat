@echo off
title Multi-Input NLP Text Summarization System
color 0A

echo ====================================================================
echo          MULTI-INPUT NLP TEXT SUMMARIZATION SYSTEM
echo              Academic Project - 5th Semester NLP
echo ====================================================================
echo.

:: Check Python installation
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in system PATH.
    pause
    exit /b 1
)

:: Check Node.js installation
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Node.js is not installed or not in system PATH.
    pause
    exit /b 1
)

echo [1/3] Checking and installing Python backend dependencies...
python -m pip install -r backend\requirements.txt

echo.
echo [2/3] Checking and installing Frontend dependencies...
cd frontend
if not exist node_modules (
    echo Installing frontend packages with npm...
    call npm install
)
cd ..

echo.
echo [3/3] Launching Backend and Frontend servers...
echo.
echo Starting FastAPI Backend on http://localhost:8000 ...
start "NLP Summarizer - Backend" cmd /k "python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload"

timeout /t 3 /nobreak >nul

echo Starting Vite React Frontend on http://localhost:5173 ...
start "NLP Summarizer - Frontend" cmd /k "cd frontend && npm run dev"

timeout /t 3 /nobreak >nul

echo.
echo ====================================================================
echo System launched successfully!
echo.
echo - Frontend Dashboard: http://localhost:5173
echo - Backend API Docs:   http://localhost:8000/docs
echo - Academic Viva Guide: http://localhost:5173/viva
echo ====================================================================
echo.
echo Keep this window open or press any key to close the launcher.
pause >nul
