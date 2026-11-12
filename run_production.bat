@echo off
setlocal
echo ==========================================================
echo       QUANTUM ESTATE X - PRODUCTION UNIFIED LAUNCHER
echo ==========================================================
echo Starting unified server on http://localhost:8000...
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0run_production.ps1"
pause

