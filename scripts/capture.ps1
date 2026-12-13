# Capture desktop + mobile-width screenshots of the local dev server
# for visual comparison over time. Start dev.ps1 first, then run:
#   .\scripts\capture.ps1
# Shots land in screenshots\compare\<yyyy-MM-dd-HHmmss>\{desktop,mobile}.png
# Note: the mobile shot is a 390px CSS viewport with hidden (overlay-
# style) scrollbars, which is what drives the responsive layout. It
# is not full device emulation (no touch, mobile user-agent, or
# device pixel ratio) -- use the Chrome/Edge device toolbar or a real
# phone for that.
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
try {
    Invoke-WebRequest -UseBasicParsing -TimeoutSec 5 http://127.0.0.1:5000/ | Out-Null
} catch {
    throw "Dev server not reachable at http://127.0.0.1:5000/ -- start .\scripts\dev.ps1 first."
}
$chrome = @(
    "$env:ProgramFiles\Google\Chrome\Application\chrome.exe",
    "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
    "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe",
    "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe"
) | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $chrome) { throw "Chrome or Edge not found." }
$stamp = Get-Date -Format "yyyy-MM-dd-HHmmss"
$out = Join-Path (Get-Location) "screenshots\compare\$stamp"
New-Item -ItemType Directory -Force $out | Out-Null
function Capture($Name, $Width, $Height, $Extra) {
    $profile = Join-Path $env:TEMP "jpl-capture-$Name-$stamp"
    $file = Join-Path $out "$Name.png"
    $args = @("--headless", "--no-sandbox", "--disable-gpu",
              "--user-data-dir=$profile",
              "--virtual-time-budget=5000",
              "--window-size=$Width,$Height",
              "--screenshot=$file") + $Extra + @("http://127.0.0.1:5000/")
    & $chrome @args
    if ($LASTEXITCODE -ne 0) { throw "Capture failed for $Name (exit $LASTEXITCODE)." }
    if (-not (Test-Path $file)) { throw "Capture produced no file for $Name." }
    Remove-Item -Recurse -Force $profile -ErrorAction SilentlyContinue
}
Capture "desktop" 1440 900 @()
Capture "mobile" 390 844 @("--hide-scrollbars")
Write-Host "Saved $out\desktop.png and $out\mobile.png"
