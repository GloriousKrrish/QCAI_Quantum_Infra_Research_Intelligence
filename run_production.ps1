# Set encoding
$OutputEncoding = [System.Text.Encoding]::UTF8

# Resolve working directories
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
if (Test-Path "$scriptDir\Quantum_Infra_Industry_Intelligence-main") {
    $projectRoot = "$scriptDir\Quantum_Infra_Industry_Intelligence-main"
} else {
    $projectRoot = $scriptDir
}

$backendDir = "$projectRoot"
$frontendDir = "$projectRoot\frontend"

# Configure dependency paths
$codexDeps = "C:\Users\Krrish Pawar\.cache\codex-runtimes\codex-primary-runtime\dependencies"
$pythonExe = "$codexDeps\python\python.exe"
$nodeBin = "$codexDeps\node\bin"
$pnpmBin = "$codexDeps\bin\fallback"

if (-not (Test-Path $pythonExe)) {
    $pythonExe = "python"
}

# Augment PATH
$env:PATH = "$nodeBin;$pnpmBin;$codexDeps\python;$codexDeps\python\Scripts;" + $env:PATH

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "       QUANTUM ESTATE X — PRODUCTION UNIFIED LAUNCHER      " -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "Project Root: $projectRoot" -ForegroundColor Gray
Write-Host "Python:       $pythonExe" -ForegroundColor Gray
Write-Host "----------------------------------------------------------" -ForegroundColor DarkGray

# 1. Build Frontend Assets
Write-Host "[1/2] Building Frontend Production Bundle..." -ForegroundColor Yellow
Set-Location $frontendDir
npm.cmd run build

if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Frontend build failed!" -ForegroundColor Red
    exit 1
}

# 2. Launch Unified Production Server (Port 8000)
Write-Host "[2/2] Launching Unified Production Server on http://localhost:8000..." -ForegroundColor Green
Write-Host "-> React 19 SPA & 3D WebGL Digital Twin: http://localhost:8000" -ForegroundColor Cyan
Write-Host "-> OpenAPI / Swagger Interactive Docs:   http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "-> Unified Backend Health Check:         http://localhost:8000/api/health" -ForegroundColor Cyan

Set-Location $backendDir
& $pythonExe -m uvicorn backend.main:app --host 0.0.0.0 --port 8000

