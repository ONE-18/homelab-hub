#!/usr/bin/env bash
set -euo pipefail
# Dev helper (bash) to run backend: create venv, install deps, migrate, start
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT/backend"
# Load backend/.env if present (simple parser: skip comments, export KEY=VALUE)
if [ -f .env ]; then
  echo "Loading backend/.env"
  # Read each non-empty, non-comment line and export the key and the rest of the value
  while IFS='=' read -r key val; do
    # skip blank lines and comments
    case "$key" in
      ""|\#*) continue ;;
    esac
    # trim whitespace from key
    key=$(echo "$key" | sed -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//')
    # if no key after trimming, skip
    [ -z "$key" ] && continue
    # val may be empty; preserve full value (including braces/quotes)
    # remove a single leading space if present
    val="${val# }"
    export "$key"="$val"
  done < .env
fi

# Ensure data directory exists (SQLite DB path: ../data/homelab-hub.db)
REPO_DATA_DIR="$REPO_ROOT/data"
if [ ! -d "$REPO_DATA_DIR" ]; then
  echo "Creating data directory: $REPO_DATA_DIR"
  mkdir -p "$REPO_DATA_DIR"
fi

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
