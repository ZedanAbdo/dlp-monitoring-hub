$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$backendPath = Join-Path $projectRoot "backend"
$frontendPath = Join-Path $projectRoot "frontend"

if (-not (Test-Path (Join-Path $backendPath ".env"))) {
    Copy-Item (Join-Path $backendPath ".env.example") (Join-Path $backendPath ".env")
}

$backendCommand = @"
Set-Location '$backendPath'
if (-not (Test-Path '.venv')) { python -m venv .venv }
. .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m app.seed_data --reset
uvicorn app.main:app --reload
"@

$frontendCommand = @"
Set-Location '$frontendPath'
npm install
npm run dev
"@

Start-Process powershell -ArgumentList "-NoExit", "-Command", $backendCommand | Out-Null
Start-Sleep -Seconds 3
Start-Process powershell -ArgumentList "-NoExit", "-Command", $frontendCommand | Out-Null

Write-Host ""
Write-Host "Demo mode is starting in two PowerShell windows."
Write-Host "Backend:  http://127.0.0.1:8000/api/docs"
Write-Host "Frontend: http://127.0.0.1:5173"
Write-Host ""
Write-Host "The backend startup resets the SQLite demo database and seeds fictional alert and case data."
