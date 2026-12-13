# Local dev preview: creates .venv on first run, installs deps, starts
# Flask with auto-reload at http://127.0.0.1:5000
# Usage (PowerShell, from repo root):  .\scripts\dev.ps1
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
if (-not (Test-Path ".venv\Scripts\python.exe")) {
    Write-Host "Creating .venv ..."
    py -m venv .venv
    .\.venv\Scripts\python -m pip install -r requirements.txt -r requirements-dev.txt
}
Write-Host "Starting dev server at http://127.0.0.1:5000 (phone on same Wi-Fi: http://<your-pc-ip>:5000) (Ctrl+C to stop)"
.\.venv\Scripts\python -m flask --app app run --debug --host 0.0.0.0 --port 5000
