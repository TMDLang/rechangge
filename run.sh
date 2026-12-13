#!/bin/sh
set -e

if [ ! -d "venv" ]; then
  PYTHON_BIN="$(command -v python3.14 || command -v python3.13 || command -v python3.12 || command -v python3)"
  "$PYTHON_BIN" -m venv venv
  . venv/bin/activate
  pip install --upgrade pip
  pip install -r requirements.txt
else
  . venv/bin/activate
fi

exec mkdocs serve --dirty "$@"
