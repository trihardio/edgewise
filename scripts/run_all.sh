#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────────────────
# RUN ALL: every setup step that couldn't run in the cloud sandbox. Safe to re-run.
#   make run-all        (or say "run all" to Claude Code in VS Code)
# Checklist version with explanations: RUN_ALL.md
# ─────────────────────────────────────────────────────────────────────────────
set -u
cd "$(dirname "$0")/.."
ok()   { printf "  \033[32m✓\033[0m %s\n" "$1"; }
warn() { printf "  \033[33m!\033[0m %s\n" "$1"; NEEDS_YOU+=("$1"); }
step() { printf "\n\033[1m%s\033[0m\n" "$1"; }
NEEDS_YOU=()

step "1/12 Python"
BASEPY=$(make -s basepy)  # the Makefile owns the lookup, so `make setup` by hand agrees
if "$BASEPY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' 2>/dev/null; then
  ok "$("$BASEPY" --version) ($BASEPY)"
else
  warn "Python 3.11+ needed → brew install python@3.12  or  uv python install 3.12  (then re-run)"; exit 1
fi

step "2/12 Virtualenv + dependencies"
if [ ! -x .venv/bin/python ] || ! .venv/bin/python -c 'import pandas, yaml, backtesting, yfinance, ccxt' 2>/dev/null; then
  make setup >/tmp/edgewise-setup.log 2>&1 && ok "installed (log: /tmp/edgewise-setup.log)" || warn "make setup failed, see /tmp/edgewise-setup.log"
else
  ok ".venv ready"
fi

step "3/12 Tests"
make test >/tmp/edgewise-test.log 2>&1 && ok "$(tail -1 /tmp/edgewise-test.log)" || warn "tests failed, see /tmp/edgewise-test.log"

step "4/12 Agent Map + Agent Canvas (with your local paths for 'Edit in VS Code')"
make map >/dev/null 2>&1 && ok "vault/00-System/Agent Map.md + docs/agent-canvas.html" || warn "make map failed"

step "5/12 Claude Code subagents"
make sync-claude >/dev/null 2>&1 && ok ".claude/agents/edgewise/ refreshed" || warn "make sync-claude failed"

step "6/12 Claude Code CLI on your subscription"
if command -v claude >/dev/null 2>&1; then
  ok "claude found: $(command -v claude)"
  if [ -n "${ANTHROPIC_API_KEY:-}" ]; then
    warn "ANTHROPIC_API_KEY is set in your shell, so claude -p would bill the API. Remove it from ~/.zshrc (Edgewise strips it for agent runs anyway)"
  else
    ok "no API key in env → subscription login is used"
  fi
else
  warn "Install Claude Code (https://code.claude.com/docs/en/setup), run 'claude' once and /login with your Claude account"
fi

step "7/12 Offline demo backtest"
make demo >/tmp/edgewise-demo.log 2>&1 && ok "$(grep -m1 'verdict' /tmp/edgewise-demo.log)" || warn "demo failed, see /tmp/edgewise-demo.log"

step "8/12 Real-data smoke test (BTC 4h from Binance via ccxt)"
if make backtest s=strategies/examples/ema-pullback.yaml symbol=BINANCE:BTCUSDT start=2023-01-01 >/tmp/edgewise-bt.log 2>&1; then
  ok "$(grep -m1 'verdict' /tmp/edgewise-bt.log) → report in vault/40-Backtests/"
else
  warn "real-data backtest failed (network or exchange region block?), see /tmp/edgewise-bt.log. Try symbol=NASDAQ:SPY tf=1d"
fi

step "9/12 Git + private GitHub repo"
if [ ! -d .git ]; then git init -q -b main && git add -A && git commit -qm "Edgewise scaffold" && ok "git initialised"; fi
if git remote get-url origin >/dev/null 2>&1; then
  ok "remote: $(git remote get-url origin)"
  git fetch -q origin 2>/dev/null && ok "GitHub reachable" || warn "can't reach GitHub. Run: gh auth login (or set up git credentials)"
else
  if command -v gh >/dev/null 2>&1; then
    gh repo create edgewise --private --source=. --push && ok "private repo created" || warn "gh repo create failed. Run: gh auth login"
  else
    warn "Install GitHub CLI (brew install gh), run gh auth login, then: gh repo create edgewise --private --source=. --push"
  fi
fi

step "10/12 Terminal UI (web build that the API and the Mac app serve)"
if command -v npm >/dev/null 2>&1; then
  { make ui-setup && make ui-build; } >/tmp/edgewise-ui.log 2>&1 && ok "ui/dist built" || warn "UI build failed, see /tmp/edgewise-ui.log"
else
  warn "Node.js is needed for the UI and the Mac app → install it from https://nodejs.org (then re-run)"
fi

step "11/12 Mac desktop app"
if command -v npm >/dev/null 2>&1; then
  { make desktop-setup && make desktop-app; } >/tmp/edgewise-desktop.log 2>&1 \
    && ok "$(ls -d desktop/out/*/*.app 2>/dev/null | head -1) (drag it to /Applications)" \
    || warn "Mac app build failed, see /tmp/edgewise-desktop.log"
fi

step "12/12 On-chain label packs (the Insider screen's exchange labels; free, pinned commit)"
make onchain-labels >/tmp/edgewise-onchain.log 2>&1 && ok "data/onchain/tagpacks/ (log: /tmp/edgewise-onchain.log)" || warn "label packs not fetched, see /tmp/edgewise-onchain.log"

printf "\n\033[1mDone.\033[0m\n"
if [ ${#NEEDS_YOU[@]} -gt 0 ]; then
  printf "\n\033[1mNeeds you:\033[0m\n"; for x in "${NEEDS_YOU[@]}"; do printf "  • %s\n" "$x"; done
fi
printf "\nManual items that are always yours: RUN_ALL.md → 'Only you can do these'\n"
