#!/bin/bash
# The one-click start (D-181): double-click Lemma.command in the repo folder. It asks before it installs a missing tool,
# signs in to Claude, sets up Python, builds the web UI and the Mac app for this folder when they are missing or older
# than their code, then opens the Mac app. The app runs `make api` itself on every launch.
# `bash scripts/launch.sh login` does only the Claude part: the Mac app's "Sign in to Claude" button runs that.
set -euo pipefail
cd "$(dirname "$0")/.."
# Where Anthropic's and uv's installers and Homebrew put their commands; a fresh install is not on PATH yet.
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"

say() { printf '\n%s\n' "$*"; }
pause() { read -r -p "Press Return to close this window. " _ || true; }
stop() { say "$*"; STOPPED=1; pause; exit 1; }
ask() { local a; read -r -p "$1 [y/N] " a || return 1; [[ $a =~ ^[Yy]([Ee][Ss])?$ ]]; }
trap 'rc=$?; [ $rc -eq 0 ] || [ -n "${STOPPED:-}" ] || { say "Something above failed (exit $rc). Fix it, then double-click Lemma.command again."; pause; }' EXIT

claude_in() { env -u ANTHROPIC_API_KEY claude auth status 2>/dev/null | grep -Eq '"loggedIn"[[:space:]]*:[[:space:]]*true'; }

claude_login() {
  if ! command -v claude >/dev/null; then
    say "Claude Code (the claude command) is missing. The bots and the news summary run on it, on your Claude subscription."
    if ask "Install it now with Anthropic's installer (curl -fsSL https://claude.ai/install.sh | bash)?"; then
      curl -fsSL https://claude.ai/install.sh | bash || say "! The Claude installer failed (see above)."
      hash -r
    fi
  fi
  if ! command -v claude >/dev/null; then
    say "! No Claude Code: the app works, but bots and AI summaries stay off until it is installed."
    return 0
  fi
  if ! claude_in; then
    say "Sign in to Claude: a browser page opens. Sign in with your Claude account (Pro or Max)."
    env -u ANTHROPIC_API_KEY claude auth login --claudeai || true
  fi
  if claude_in; then say "✓ Claude: signed in."
  else say "! Claude is not signed in: the app works, but bots and AI summaries stay off until you sign in."; fi
}

if [ "${1:-}" = login ]; then
  claude_login
  say "Done. You can close this window and go back to the app."
  exit 0
fi

# ── tools ────────────────────────────────────────────────────────────────────────────────────────────────────────────
if ! xcode-select -p >/dev/null 2>&1; then
  say "Apple's Command Line Tools (make, git) are missing."
  ask "Install them now? macOS opens its own installer." && xcode-select --install || true
  stop "Finish Apple's installer, then double-click Lemma.command again."
fi

need_npm() {  # Node builds the web UI and the Mac app; Electron and its packager need 22.12 or newer
  if command -v node >/dev/null && node -e 'const [a,b]=process.versions.node.split(".").map(Number);process.exit(a>22||(a===22&&b>=12)?0:1)'; then
    return 0
  fi
  say "Node.js 22.12 or newer is needed once, to build the app (found: $(node --version 2>/dev/null || echo none))."
  ask "Open the Node.js download page? Install the macOS installer (LTS) from it." && open https://nodejs.org/en/download || true
  stop "After installing Node.js, double-click Lemma.command again."
}
[ -f ui/dist/index.html ] || need_npm  # a fresh copy: ask now, before the long steps

if [ ! -x .venv/bin/python ]; then
  py_ok() { "$1" -c 'import sys; sys.exit(sys.version_info < (3, 11))' 2>/dev/null; }
  if ! py_ok "$(make -s basepy)"; then
    say "Python 3.11 or newer is missing (macOS ships 3.9)."
    if ! command -v uv >/dev/null; then
      ask "Install uv, Astral's Python manager (curl -LsSf https://astral.sh/uv/install.sh | sh), and Python 3.13 with it?" \
        || stop "Lemma needs Python 3.11 or newer. Install it, then double-click Lemma.command again."
      curl -LsSf https://astral.sh/uv/install.sh | sh
      hash -r
    elif ! ask "Install Python 3.13 with uv (uv python install 3.13)?"; then
      stop "Lemma needs Python 3.11 or newer. Install it, then double-click Lemma.command again."
    fi
    uv python install 3.13
    py_ok "$(make -s basepy)" || stop "Python 3.13 was installed, but make does not find it: run 'uv python find' and tell Claude."
  fi
fi

claude_login

# ── setup and builds (each only when missing or older than its code) ────────────────────────────────────────────────
if [ ! -x .venv/bin/python ]; then
  say "Installing the Python backend (make setup, a few minutes the first time)…"
  make setup
  touch .venv/.launch-installed
elif [ pyproject.toml -nt .venv/.launch-installed ]; then
  say "The backend's package list changed: updating the Python packages…"
  .venv/bin/pip install -e ".[all,dev]"
  touch .venv/.launch-installed
fi

if [ ! -f ui/dist/index.html ] || [ -n "$(find ui/src ui/index.html ui/package.json ui/vite.config.ts ui/tsconfig.json -newer ui/dist/index.html -print -quit)" ]; then
  need_npm
  [ ui/package-lock.json -nt ui/node_modules/.package-lock.json ] && make ui-setup
  say "Building the web UI (make ui-build)…"
  if ! make ui-build; then
    [ -f ui/dist/index.html ] || stop "The web UI did not build (see above)."
    say "! The web UI did not build (see above): the app shows the previous build."
  fi
fi

name="$(.venv/bin/python -c 'import yaml; print(yaml.safe_load(open("config/settings.yaml"))["app"]["name"])')"
built_app() { ls -dt desktop/out/"$name"-darwin-*/"$name".app 2>/dev/null | head -1 || true; }  # none yet: empty, not an exit
app="$(built_app)"
stamp="$app/Contents/Resources/repo-root.json"
if [ -z "$app" ] || ! .venv/bin/python -c 'import json, os, sys; sys.exit(json.load(open(sys.argv[1]))["repoRoot"] != os.getcwd())' "$stamp" 2>/dev/null \
   || [ -n "$(find desktop -maxdepth 1 -type f \( -name '*.js' -o -name '*.html' -o -name 'package.json' \) -newer "$stamp" -print -quit)" ]; then
  need_npm
  [ desktop/package-lock.json -nt desktop/node_modules/.package-lock.json ] && make desktop-setup
  say "Building the $name Mac app for this folder (make desktop-app)…"
  make desktop-app
  app="$(built_app)"
fi

say "Opening $name. It starts the backend (make api) by itself; the first start takes up to a minute."
open "$app"
say "You can close this window. Next time open $name from the Dock, or double-click Lemma.command again after an update."
