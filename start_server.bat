@echo off
title Quantum ML Studio - Server
echo ======================================================================
echo                  LAUNCHING QUANTUM ML STUDIO
echo ======================================================================
echo.

if not exist ".venv\Scripts\python.exe" (
    echo [!] Virtual environment not found. Running setup first...
    call setup_env.bat
)

echo Starting Quantum ML Studio FastAPI Server on http://127.0.0.1:8000 ...
echo Press Ctrl+C in this console to stop the server.
echo.

:: Automatically open browser after 2 seconds
start "" http://127.0.0.1:8000

:: Start server
.\.venv\Scripts\python.exe -m uvicorn backend.app:app --host 127.0.0.1 --port 8000 --reload
