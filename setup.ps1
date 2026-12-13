$ErrorActionPreference = "Stop"
Write-Host "=== JARVIS setup ===" -ForegroundColor Cyan
if (-not (Get-Command py -ErrorAction SilentlyContinue)) { throw "Python launcher not found. Install Python 3.10+ first." }
if (-not (Get-Command node -ErrorAction SilentlyContinue)) { throw "Node.js not found. Install Node.js 20+ first." }
if (-not (Test-Path "backend\.venv")) { py -m venv backend\.venv }
& "backend\.venv\Scripts\python.exe" -m pip install --upgrade pip
& "backend\.venv\Scripts\python.exe" -m pip install -r backend\requirements.txt
& "backend\.venv\Scripts\python.exe" -m playwright install chromium
if (-not (Test-Path "backend\.env")) { Copy-Item "backend\.env.example" "backend\.env" }
Push-Location desktop
npm install
Pop-Location
if (Get-Command ollama -ErrorAction SilentlyContinue) {
  Write-Host "Downloading local model qwen2.5:3b (one-time download)..." -ForegroundColor Yellow
  ollama pull qwen2.5:3b
} else {
  Write-Host "Ollama not found. Install it from https://ollama.com, then run: ollama pull qwen2.5:3b" -ForegroundColor Yellow
}
Write-Host "Setup complete. Run .\start.ps1" -ForegroundColor Green
