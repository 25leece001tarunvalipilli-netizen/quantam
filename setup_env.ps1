# Quantum ML Studio - PowerShell Setup Script
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "          QUANTUM ML STUDIO - AUTOMATED ENVIRONMENT SETUP" -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host ""

# 1. Check Python 3.11
Write-Host "[1/3] Checking Python 3.11 installation..." -ForegroundColor Yellow
try {
    $pyVer = & py -3.11 --version 2>&1
    Write-Host "Found: $pyVer" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Python 3.11 is required for full binary compatibility with Qiskit and Qiskit-ML." -ForegroundColor Red
    Write-Host "Please install Python 3.11 from https://www.python.org/downloads/"
    exit 1
}

# 2. Virtual Environment
Write-Host "`n[2/3] Setting up Python 3.11 virtual environment (.venv)..." -ForegroundColor Yellow
if (-not (Test-Path ".venv")) {
    & py -3.11 -m venv .venv
    Write-Host "Virtual environment (.venv) created." -ForegroundColor Green
} else {
    Write-Host "Existing .venv directory found." -ForegroundColor Green
}

# 3. Dependencies
Write-Host "`n[3/3] Installing Qiskit, Qiskit-ML, FastAPI, and scientific packages..." -ForegroundColor Yellow
$venvPython = ".\.venv\Scripts\python.exe"
& $venvPython -m pip install --upgrade pip setuptools wheel
& $venvPython -m pip install -r requirements.txt

Write-Host "`n======================================================================" -ForegroundColor Cyan
Write-Host "   SETUP COMPLETE! Run .\start_server.ps1 to launch the web platform." -ForegroundColor Green
Write-Host "======================================================================" -ForegroundColor Cyan
