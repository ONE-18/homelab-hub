<#
PowerShell helper to run backend dev environment on Windows.
Creates a virtualenv if missing, installs requirements, runs alembic migrations
and starts the backend via `python wsgi.py`.
#>

$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location (Join-Path $RepoRoot "..\backend")

$venvPython = Join-Path $PWD '.venv\Scripts\python.exe'
$venvPip = Join-Path $PWD '.venv\Scripts\pip.exe'

if (-not (Test-Path $venvPython)) {
    Write-Output "Creating virtual environment .venv..."
    python -m venv .venv
    if (Test-Path $venvPip) {
        & $venvPip install -r requirements.txt
    }
}

# Run migrations if alembic is present
if (Test-Path .\alembic.ini) {
    Write-Output "Applying migrations..."
    & $venvPython -m alembic upgrade head
}

Write-Output "Starting backend (python wsgi.py)..."
& $venvPython wsgi.py
