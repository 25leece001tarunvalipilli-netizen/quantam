@echo off
title Quantum ML Studio - Environment Setup
echo ======================================================================
echo           QUANTUM ML STUDIO - AUTOMATED ENVIRONMENT SETUP
echo ======================================================================
echo.

:: Check for Python 3.11
echo [1/3] Checking Python 3.11 installation...
py -3.11 --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python 3.11 was not found on your system.
    echo Please install Python 3.11 (64-bit) from https://www.python.org/downloads/
    pause
    exit /b 1
)

:: Create Virtual Environment
echo [2/3] Setting up Python 3.11 virtual environment (.venv)...
if not exist ".venv" (
    py -3.11 -m venv .venv
    echo Virtual environment created successfully.
) else (
    echo Existing virtual environment detected.
)

:: Upgrade pip and install dependencies
echo.
echo [3/3] Installing Qiskit, Qiskit-ML, FastAPI, and scientific packages...
call .\.venv\Scripts\activate.bat
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r requirements.txt

echo.
echo ======================================================================
echo    SETUP COMPLETED SUCCESSFULLY!
echo    You can now run 'start_server.bat' to launch the web studio.
echo ======================================================================
echo.
pause
