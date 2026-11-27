param (
    [string]$Password = ""
)

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "  ExpoAI - Local PostgreSQL Automatic Setup & Migration" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan

$PythonExe = ".\.venv\Scripts\python.exe"

if (-not (Test-Path $PythonExe)) {
    Write-Error "Virtual environment not found at $PythonExe. Please ensure .venv exists."
    exit 1
}

if ($Password -ne "") {
    & $PythonExe setup_db.py --password $Password
} else {
    & $PythonExe setup_db.py
}
