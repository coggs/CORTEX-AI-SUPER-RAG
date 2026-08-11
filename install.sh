#!/bin/bash
set -euo pipefail

PYTHON_BIN="${PYTHON_BIN:-python3}"

if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
  echo "Python was not found: $PYTHON_BIN" >&2
  exit 1
fi

"$PYTHON_BIN" - <<'PY'
import sys

if not ((3, 10) <= sys.version_info[:2] <= (3, 12)):
    raise SystemExit("Use Python 3.10, 3.11 or 3.12 for the Torch reranker")
PY

"$PYTHON_BIN" -m venv .venv
.venv/bin/python -m pip install -r requirements.txt

if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created .env from .env.example"
  echo "Add the local database passwords before starting the application"
fi

echo "Installation complete"
echo "Run: .venv/bin/python -m streamlit run app.py"
