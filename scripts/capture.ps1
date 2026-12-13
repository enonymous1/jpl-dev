# Capture desktop + mobile screenshots of the local dev server for
# visual comparison over time. Start dev.ps1 first, then run:
#   .\scripts\capture.ps1
# Shots land in screenshots\compare\<yyyy-MM-dd-HHmm>\{desktop,mobile}.png
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
$chrome = @(
    "$env:ProgramFiles\Google\Chrome\Application\chrome.exe",
    "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
    "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe",
    "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe"
) | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $chrome) { throw "Chrome or Edge not found." }
$stamp = Get-Date -Format "yyyy-MM-dd-HHmm"
$out = Join-Path "screenshots\compare" $stamp
New-Item -ItemType Directory -Force $out | Out-Null
& $chrome --headless --no-sandbox --disable-gpu --window-size=1440,900 --screenshot="$out\desktop.png" http://127.0.0.1:5000/
& $chrome --headless --no-sandbox --disable-gpu --hide-scrollbars --window-size=390,844 --screenshot="$out\mobile.png" http://127.0.0.1:5000/
Write-Host "Saved $out\desktop.png and $out\mobile.png"
