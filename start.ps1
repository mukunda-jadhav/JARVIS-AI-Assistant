$ErrorActionPreference = "Stop"
if (-not (Test-Path "backend\.venv\Scripts\python.exe")) { throw "Run .\setup.ps1 first." }
$root = (Get-Location).Path
$backendCommand = "Set-Location '$root\backend'; .\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000"
$desktopCommand = "Set-Location '$root\desktop'; npm run dev"
Start-Process powershell -ArgumentList "-NoExit", "-Command", $backendCommand
Start-Sleep -Seconds 2
Start-Process powershell -ArgumentList "-NoExit", "-Command", $desktopCommand
Write-Host "JARVIS launch commands started. Keep both terminal windows open." -ForegroundColor Green
