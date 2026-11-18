# Start Skarva (Demo or Development) in THIS PowerShell window and keep it open.
# Usage:  powershell -ExecutionPolicy Bypass -File start-skarva.ps1            (port 39271)
#         powershell -ExecutionPolicy Bypass -File start-skarva.ps1 -Port 39273
param([int]$Port = 39271)
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
Write-Host "Skarva start script. Folder: $here"
if (-not (Get-Command python -ErrorAction SilentlyContinue)) { Write-Host 'STOP: python not found on PATH.' -ForegroundColor Red; exit 1 }
if (-not (Get-NetTCPConnection -State Listen -LocalPort 11434 -ErrorAction SilentlyContinue)) {
    Write-Host 'STOP: Ollama is not running (port 11434). Start Ollama from the Start menu, then run this again.' -ForegroundColor Red; exit 1 }
if (Get-NetTCPConnection -State Listen -LocalPort $Port -ErrorAction SilentlyContinue) {
    Write-Host "STOP: port $Port is already in use. Skarva may already be running in another window." -ForegroundColor Red; exit 1 }
$env:SKARVA_PORT = "$Port"
python -u (Join-Path $here 'listener_router.py') serve
