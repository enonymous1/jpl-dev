# Local dev preview: creates .venv on first run, installs deps, starts
# Flask with auto-reload at http://127.0.0.1:5000
# Usage (PowerShell, from repo root):  .\scripts\dev.ps1
# Phone preview on the same Wi-Fi:      .\scripts\dev.ps1 -Lan
# -Lan binds all interfaces, so the Werkzeug debugger is disabled in
# that mode (reload stays on). Never expose the debugger to a network.
param([switch]$Lan)
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
if (-not (Test-Path ".venv\Scripts\python.exe")) {
    Write-Host "Creating .venv ..."
    py -m venv .venv
    .\.venv\Scripts\python -m pip install -r requirements.txt -r requirements-dev.txt
}
if ($Lan) {
    Write-Host "Starting dev server on your LAN at http://<your-pc-ip>:5000 (debugger off, Ctrl+C to stop)"
    .\.venv\Scripts\python -m flask --app app run --debug --no-debugger --host 0.0.0.0 --port 5000
} else {
    Write-Host "Starting dev server at http://127.0.0.1:5000 (Ctrl+C to stop)"
    .\.venv\Scripts\python -m flask --app app run --debug --host 127.0.0.1 --port 5000
}
