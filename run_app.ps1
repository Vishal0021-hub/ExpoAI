<#
.SYNOPSIS
    Single-command local runner for ExpoAI (FastAPI Backend + React Vite Dashboard).

.DESCRIPTION
    1. Verifies Python 3.12 virtual environment (.venv) and frontend node_modules.
    2. Runs idempotent database seeding (data/expoai_dev.db).
    3. Starts FastAPI backend on http://127.0.0.1:8000 (OpenAPI: http://127.0.0.1:8000/docs).
    4. Starts React + Vite frontend on http://localhost:5173.

    To run automated tests instead:
      .\.venv\Scripts\python.exe -m pytest ml/tests/ backend/tests/ -v
      cd frontend; npm test
#>

param(
    [switch]$ForceSeed
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

$PythonExe = Join-Path $Root ".venv\Scripts\python.exe"
if (-not (Test-Path $PythonExe)) {
    throw "Python 3.12 .venv not found at $PythonExe"
}

if (-not (Test-Path (Join-Path $Root "frontend\node_modules"))) {
    Write-Host "[ExpoAI] Installing frontend dependencies..." -ForegroundColor Cyan
    Push-Location (Join-Path $Root "frontend")
    npm install
    Pop-Location
}

$DevDb = Join-Path $Root "data\expoai_dev.db"
if ($ForceSeed -or (-not (Test-Path $DevDb) -and -not $env:DATABASE_URL)) {
    Write-Host "[ExpoAI] Initializing database (seeding once)..." -ForegroundColor Cyan
    & $PythonExe -m backend.app.database.seed
} else {
    Write-Host "[ExpoAI] Database already initialized & models ready. Skipping re-seed." -ForegroundColor Green
}

Write-Host "[ExpoAI] Starting FastAPI backend on http://127.0.0.1:8000 ..." -ForegroundColor Green
$BackendProc = Start-Process -FilePath $PythonExe `
    -ArgumentList "-m", "uvicorn", "backend.app.main:app", "--host", "127.0.0.1", "--port", "8000" `
    -WorkingDirectory $Root `
    -PassThru

Write-Host "[ExpoAI] Starting React Vite frontend on http://localhost:5173 ..." -ForegroundColor Green
Write-Host "[ExpoAI] Press Ctrl+C to stop the frontend; stop backend PID $($BackendProc.Id) when done." -ForegroundColor Yellow

try {
    Push-Location (Join-Path $Root "frontend")
    npm run dev -- --port 5173
}
finally {
    Pop-Location
    if ($BackendProc -and -not $BackendProc.HasExited) {
        Stop-Process -Id $BackendProc.Id -Force -ErrorAction SilentlyContinue
        Write-Host "[ExpoAI] Stopped FastAPI backend (PID $($BackendProc.Id))." -ForegroundColor Yellow
    }
}
