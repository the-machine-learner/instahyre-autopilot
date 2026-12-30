#!/bin/bash
# Instahyre Autopilot: installs everything from nothing. See the README.
#   curl -fsSL https://raw.githubusercontent.com/the-machine-learner/instahyre-autopilot/main/install.sh | bash
# Puts the project in ~/instahyre-autopilot and installs Claude Code if it is missing. Uses no administrator password.
set -euo pipefail

main() {   # everything is inside a function, so a half-finished download runs nothing
  local dir="${AUTOPILOT_DIR:-$HOME/instahyre-autopilot}"
  local source="${AUTOPILOT_SOURCE:-https://github.com/the-machine-learner/instahyre-autopilot/archive/refs/heads/main.tar.gz}"
  local claude

  echo "Instahyre Autopilot: installing into $dir"
  if [ -f "$dir/setup.sh" ]; then
    echo "The folder is already there. Keeping your files and checking the installation."
  elif [ -e "$dir" ]; then
    echo "STOPPED: $dir exists but is something else. Rename it, then run this again." >&2; exit 1
  else
    local tmp; tmp=$(mktemp -d)
    curl -fsSL --retry 3 "$source" -o "$tmp/project.tgz" || { echo "STOPPED: could not download the project. Check the internet connection." >&2; exit 1; }
    mkdir "$tmp/project"
    tar -xzf "$tmp/project.tgz" -C "$tmp/project" --strip-components 1
    mkdir -p "$(dirname "$dir")"
    mv "$tmp/project" "$dir"
    rm -rf "$tmp"
  fi
  bash "$dir/setup.sh" </dev/null

  claude=$(command -v claude || true)
  [ -n "$claude" ] || { [ -x "$HOME/.local/bin/claude" ] && claude="$HOME/.local/bin/claude"; } || true
  if [ -z "$claude" ]; then
    echo "Claude Code: installing with Anthropic's official installer"
    curl -fsSL https://claude.ai/install.sh | bash
    claude="$HOME/.local/bin/claude"
    [ -x "$claude" ] || { echo "STOPPED: Claude Code did not install. See https://code.claude.com/docs/en/setup" >&2; exit 1; }
  else
    echo "Claude Code: already installed"
  fi

  echo
  echo "Everything is installed. To start, paste this line and press Enter:"
  echo
  echo "  cd \"$dir\" && \"$claude\" /setup"
  echo
  echo "The first time, Claude Code asks you to log in and to trust the folder."
}

main "$@"
