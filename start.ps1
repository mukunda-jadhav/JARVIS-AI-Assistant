$ErrorActionPreference = "Stop"
if (-not (Test-Path "backend\.venv\Scripts\python.exe")) { throw "Run .\setup.ps1 first." }
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$PWD\backend'; ..\backend\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000"
Start-Sleep -Seconds 2
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$PWD\desktop'; npm run dev"
Write-Host "JARVIS launch commands started. Keep both terminal windows open." -ForegroundColor Green
