#!/usr/bin/env bash
set -euo pipefail
# Dev helper (bash) to run backend: create venv, install deps, migrate, start
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT/backend"

if [ ! -d .venv ]; then
  python3 -m venv .venv || python -m venv .venv
  . .venv/bin/activate
  pip install -r requirements.txt
else
  . .venv/bin/activate
fi

if [ -f alembic.ini ]; then
  python -m alembic upgrade head || true
fi

python wsgi.py
