#!/bin/bash
# Installs what the tool needs inside this folder and creates your private settings files.
set -e
cd "$(dirname "$0")"
PY=${PYTHON:-python3}
command -v "$PY" >/dev/null || { echo "Python 3 is missing. Install it from https://www.python.org/downloads/"; exit 1; }
"$PY" -c 'import sys; sys.exit(sys.version_info < (3, 9))' || { echo "Python 3.9 or newer is needed. You have: $("$PY" --version)"; exit 1; }
[ -d .venv ] || "$PY" -m venv .venv
.venv/bin/python -m pip install --quiet --disable-pip-version-check -r requirements.txt
mkdir -p data logs cv
copy() { [ -e "$2" ] || { cp "$1" "$2"; echo "created $2"; }; }   # never overwrites your files
copy config.example.yaml config.yaml
copy profile.example.yaml profile.yaml
copy templates/email.example.txt templates/email.txt
copy templates/linkedin_note.example.txt templates/linkedin_note.txt
copy .env.example .env
chmod 600 .env
echo "Installed. Next: .venv/bin/python -m tool doctor"
