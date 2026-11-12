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

# Augment PATH so node, pnpm, and python are globally accessible in this session
$env:PATH = "$nodeBin;$pnpmBin;$codexDeps\python;$codexDeps\python\Scripts;" + $env:PATH

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "         QUANTUM ESTATE X — DEVELOPMENT LAUNCHER          " -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "Project Root: $projectRoot" -ForegroundColor Gray
Write-Host "Python:       $pythonExe" -ForegroundColor Gray
Write-Host "Node:         $nodeBin\node.exe" -ForegroundColor Gray
Write-Host "----------------------------------------------------------" -ForegroundColor DarkGray

# 1. Start Backend FastAPI on Port 8000
Write-Host "[1/2] Starting Backend FastAPI on http://localhost:8000..." -ForegroundColor Green
$backendProc = Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$backendDir'; & '$pythonExe' -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload" -PassThru

# 2. Start Frontend Vite on Port 8080
Write-Host "[2/2] Starting Frontend Vite dev server on http://localhost:8080..." -ForegroundColor Green
Set-Location $frontendDir
if (Get-Command pnpm.cmd -ErrorAction SilentlyContinue) {
    pnpm.cmd run dev --host 0.0.0.0 --port 8080
} elseif (Get-Command pnpm -ErrorAction SilentlyContinue) {
    pnpm run dev --host 0.0.0.0 --port 8080
} else {
    npm.cmd run dev -- --host 0.0.0.0 --port 8080
}
