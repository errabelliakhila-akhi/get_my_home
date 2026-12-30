# Starts the backend and the frontend, each in its own window.
# First run also installs everything and adds sample data.
$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$python = "$root\backend\venv\Scripts\python.exe"

Set-Location "$root\backend"
if (-not (Test-Path $python)) {
    python -m venv venv
    & $python -m pip install -r requirements.txt
}
if (-not (Test-Path .env)) { & $python setup_env.py }
& $python seed.py          # does nothing if data already exists

if (-not (Test-Path "$root\frontend\node_modules")) {
    Set-Location "$root\frontend"
    npm install
}

Start-Process powershell -ArgumentList '-NoExit', '-Command', "Set-Location '$root\backend'; & '$python' -m uvicorn app.main:app --reload"
Start-Process powershell -ArgumentList '-NoExit', '-Command', "Set-Location '$root\frontend'; npm run dev"
Set-Location $root
Write-Host "Website:  http://localhost:5173"
Write-Host "API docs: http://localhost:8000/docs"
