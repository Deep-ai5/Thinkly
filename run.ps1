# Cognify - one command to run the demo.
# Usage:  .\run.ps1          (PowerShell)
#         .\run.ps1 -Reset   (fresh database, reseeded cohort)

param(
    [switch]$Reset
)

$ErrorActionPreference = "Stop"
Set-Location -LiteralPath $PSScriptRoot

$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) {
    Write-Host "Python is not on PATH. Install Python 3.10+ and try again." -ForegroundColor Red
    exit 1
}

# Only install when a dependency is actually missing, so the demo never needs the network.
python -c "import fastapi, sympy, uvicorn, multipart" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Installing dependencies..." -ForegroundColor Yellow
    python -m pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) { exit 1 }
}

if ($Reset) {
    Remove-Item cognify.db, cognify.db-shm, cognify.db-wal -ErrorAction SilentlyContinue
    Write-Host "Database cleared; the cohort will be reseeded." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "  Cognify - the tutor that proves where the line broke" -ForegroundColor Cyan
Write-Host "  http://127.0.0.1:8000   (Ctrl+C to stop)" -ForegroundColor DarkGray
Write-Host ""

# Open the browser once the server has had a moment to bind.
Start-Process -WindowStyle Hidden -FilePath "powershell" `
    -ArgumentList "-NoProfile", "-Command", "Start-Sleep -Seconds 3; Start-Process 'http://127.0.0.1:8000'"

python -m app.main
