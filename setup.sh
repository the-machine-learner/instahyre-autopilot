#!/bin/bash
# Installs everything the tool needs INSIDE this folder: its own Python, its packages and, if Google Chrome is missing, its own
# browser. Needs nothing beforehand, no administrator password, and changes nothing else on the computer. Safe to run again.
set -euo pipefail
cd "$(dirname "$0")"
UV_VERSION=0.14.0
PYTHON_VERSION=3.12

say() { printf '%s\n' "$*"; }
stop() { printf 'STOPPED: %s\n' "$*" >&2; exit 1; }

case "$(uname -s)-$(uname -m)" in
  Darwin-arm64)  TARGET=aarch64-apple-darwin;      SUM=9f29a3f22aff771cb5695eb5e3f77e359177e6d09ea0278b0aa3928ec6b63fb1 ;;
  Darwin-x86_64) TARGET=x86_64-apple-darwin;       SUM=07fdb9ee2c47f75a690aa112499a47795d16f4d4c6003e1fb039d129a7f75f45 ;;
  Linux-x86_64)  TARGET=x86_64-unknown-linux-gnu;  SUM=5ef099434875a9c9178db4c6d058b829f9b0619aaf9258ee38dec848acc216b9 ;;
  Linux-aarch64) TARGET=aarch64-unknown-linux-gnu; SUM=8c02faed8eca1fba99194a9ee56c4795ff78d894bb28559cc2898257d7a88fef ;;
  *) stop "This works on a Mac (or Linux). This computer is $(uname -s) $(uname -m)." ;;
esac

RUNTIME="$PWD/.runtime"
export UV_PYTHON_INSTALL_DIR="$RUNTIME/python" UV_CACHE_DIR="$RUNTIME/cache" UV_NO_CONFIG=1
export PLAYWRIGHT_BROWSERS_PATH="$RUNTIME/browsers"
mkdir -p "$RUNTIME" data logs cv

working() { .venv/bin/python -c 'import playwright, yaml' >/dev/null 2>&1; }

if working; then
  say "1/3 Python: already set up"
else
  say "1/3 Python: downloading a private copy (about 1 minute)"
  if [ ! -x "$RUNTIME/uv" ]; then
    curl -fsSL --retry 3 "https://github.com/astral-sh/uv/releases/download/$UV_VERSION/uv-$TARGET.tar.gz" -o "$RUNTIME/uv.tgz" \
      || stop "Could not download. Check the internet connection and run ./setup.sh again."
    if command -v shasum >/dev/null; then GOT=$(shasum -a 256 "$RUNTIME/uv.tgz"); else GOT=$(sha256sum "$RUNTIME/uv.tgz"); fi
    [ "${GOT%% *}" = "$SUM" ] || { rm -f "$RUNTIME/uv.tgz"; stop "The download was damaged. Run ./setup.sh again."; }
    rm -rf "$RUNTIME/new" && mkdir "$RUNTIME/new"
    tar -xzf "$RUNTIME/uv.tgz" -C "$RUNTIME/new" --strip-components 1
    mv "$RUNTIME/new/uv" "$RUNTIME/uv"   # moved last, so an interrupted install starts again cleanly
    rm -rf "$RUNTIME/uv.tgz" "$RUNTIME/new"
  fi
  "$RUNTIME/uv" --quiet venv --clear --managed-python --python "$PYTHON_VERSION" .venv
  "$RUNTIME/uv" --quiet pip install --python .venv/bin/python -r requirements.txt
  working || stop "Python was installed but does not start. Delete the .venv and .runtime folders and run ./setup.sh again."
fi

if .venv/bin/python -c 'import sys; from tool import browser; sys.exit(not browser.has_chrome())'; then
  say "2/3 Browser: using your Google Chrome, with a separate profile"
elif .venv/bin/python -c 'from playwright.sync_api import sync_playwright as s
with s() as p: p.chromium.launch(headless=True).close()' >/dev/null 2>&1; then
  say "2/3 Browser: private browser already set up"
else
  say "2/3 Browser: Google Chrome is not installed, so downloading a private browser (1 to 3 minutes)"
  .venv/bin/python -m playwright install chromium >"logs/browser_install.log" 2>&1 \
    || stop "The browser download failed. See logs/browser_install.log, then run ./setup.sh again."
fi

copy() { [ -e "$2" ] || cp "$1" "$2"; }   # never overwrites your files
copy config.example.yaml config.yaml
copy profile.example.yaml profile.yaml
copy templates/email.example.txt templates/email.txt
copy templates/linkedin_note.example.txt templates/linkedin_note.txt
copy .env.example .env
chmod 600 .env
rm -rf "$RUNTIME/cache"
say "3/3 Settings files: ready"
say "Installed."
