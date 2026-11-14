@echo off
setlocal
echo ==============================================================================
echo       QCAI PLATFORM — GITHUB REPOSITORY PUSH LAUNCHER
echo ==============================================================================
echo Target: https://github.com/GloriousKrrish/QCAI_Quantum_Infra_Research_Intelligence.git
echo Branch: main
echo.
echo Executing git push -u origin main...
echo (If browser opens, click 'Authorize Git Credential Manager')
echo ==============================================================================
git push -u origin main
if %ERRORLEVEL% equ 0 (
    echo.
    echo ==============================================================================
    echo [SUCCESS] QCAI platform successfully pushed to GitHub!
    echo ==============================================================================
) else (
    echo.
    echo [NOTICE] If authentication failed, you can also push with a GitHub Personal Access Token:
    echo git push https://YOUR_GITHUB_TOKEN@github.com/GloriousKrrish/QCAI_Quantum_Infra_Research_Intelligence.git main
)
pause
