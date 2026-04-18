<#
PowerShell helper to run frontend dev server on Windows.
Installs `node_modules` if missing and runs `npm run dev` inside `frontend/`.
#>

$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location (Join-Path $RepoRoot "..\frontend")

if (-not (Test-Path (Join-Path $PWD 'node_modules'))) {
    Write-Output "Installing frontend dependencies (npm install)..."
    npm install
}

Write-Output "Starting frontend dev server (npm run dev)..."
npm run dev
