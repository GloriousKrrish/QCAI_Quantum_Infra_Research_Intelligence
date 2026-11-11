@echo off
setlocal
echo Starting Quantum Estate X (Frontend: 8080, Backend: 8000)...
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0run_dev.ps1"
pause
