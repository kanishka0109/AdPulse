#Requires -Version 5
# Windows onboarding: venv + dependencies + .env.
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)

if (-not (Test-Path venv)) {
    python -m venv venv
}
& venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-dev.txt

if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
    Write-Host "Copied .env.example -> .env. Edit DB_* and API keys before running ETL."
}

Write-Host "Setup complete. Activate with: venv\Scripts\Activate.ps1"
