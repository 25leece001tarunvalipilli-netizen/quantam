# Quantum ML Studio - PowerShell Server Launcher
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "                 LAUNCHING QUANTUM ML STUDIO" -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host ""

if (-not (Test-Path ".\.venv\Scripts\python.exe")) {
    Write-Host "[!] Virtual environment not found. Running setup first..." -ForegroundColor Yellow
    & .\setup_env.ps1
}

Write-Host "Starting Quantum ML Studio on http://127.0.0.1:8000 ..." -ForegroundColor Green
Write-Host "Opening web browser..." -ForegroundColor Cyan

# Launch default browser
Start-Process "http://127.0.0.1:8000"

# Start Uvicorn Server
& ".\.venv\Scripts\python.exe" -m uvicorn backend.app:app --host 127.0.0.1 --port 8000 --reload
