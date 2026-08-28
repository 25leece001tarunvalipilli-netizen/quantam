@echo off
title Push Quantum Project to GitHub
echo ======================================================================
echo             PUSHING QUANTUM STUDIO TO GITHUB REPOSITORY
echo ======================================================================
echo.
echo Target Repository: https://github.com/25leece001tarunvalipilli-netizen/quantam.git
echo.

set "GIT_EXE=C:\Users\valip\AppData\Local\github-copilot-git-2.53.0-3\cmd\git.exe"

if not exist "%GIT_EXE%" (
    set "GIT_EXE=git"
)

echo [1/3] Adding changes...
"%GIT_EXE%" add .

echo [2/3] Committing changes...
"%GIT_EXE%" commit -m "Update Quantum ML Studio and AI Circuit Optimizer" >nul 2>&1

echo [3/3] Pushing to GitHub (main branch)...
"%GIT_EXE%" push -u origin main

if %errorlevel% equ 0 (
    echo.
    echo ======================================================================
    echo   SUCCESSFULLY PUSHED TO GITHUB!
    echo   Your repository is ready for deployment:
    echo   https://github.com/25leece001tarunvalipilli-netizen/quantam
    echo ======================================================================
) else (
    echo.
    echo [!] If prompted for login, please authenticate in the browser or enter your GitHub Personal Access Token (PAT).
)
echo.
pause
