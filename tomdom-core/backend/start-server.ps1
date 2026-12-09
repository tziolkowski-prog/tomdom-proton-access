Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    py -3.11 -m venv .venv
}

& ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw "Dependency installation failed." }

New-Item -ItemType Directory -Force -Path ".\data" | Out-Null
$env:TOMDOM_DB_PATH = ".\data\tomdom.sqlite3"
$env:TOMDOM_MAX_RADIUS_KM = "20"

Write-Host "Starting TOMDOM CORE on http://127.0.0.1:8787"
Write-Host "API docs: http://127.0.0.1:8787/docs"
Write-Host "Stop with Ctrl+C"
& ".\.venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8787
