# RUN ALL

Steps that couldn't run in the cloud sandbox where this project was built (no package installs, no
access to your Mac's apps). **Keyword: say `run all` to Claude Code in VS Code** (or run `make run-all`).
Claude runs `scripts/run_all.sh`, fixes what it can, and reports what needs you.

## Automated (`make run-all`, safe to re-run)
- [x] Check Python 3.11+ (falls back to a uv-managed Python if system `python3` is older)
- [x] `make setup`: create `.venv`, install pandas, backtesting.py, yfinance, ccxt, matplotlib, FastAPI, Claude Agent SDK
- [x] `make test`: 88 tests (DSL sandbox, no-lookahead check for every indicator, engine fills, lots)
- [x] `make map`: regenerate Agent Map + Agent Canvas with your Mac paths (so "Edit in VS Code" links work)
- [x] `make sync-claude`: refresh `.claude/agents/edgewise/` (bots usable as Claude Code subagents)
- [x] Check the Claude Code CLI is installed and **no `ANTHROPIC_API_KEY`** is set, so agents use your subscription
- [x] `make demo`: offline backtest on synthetic data
- [x] Real-data smoke test: EMA pullback example on BTC 4h (ccxt → Binance)
- [x] Git: create the **private** GitHub repo `edgewise` and push the first commit (`gh repo create edgewise --private --source=. --push`).
      Couldn't be done from the cloud session, which can't create repos
- [x] `make ui-setup` + `make ui-build`: install and build the terminal UI into `ui/dist`
- [x] `make desktop-setup` + `make desktop-app`: build the Mac app into `desktop/out/` (drag it to /Applications)

## Only you can do these
- [ ] Install **Claude Code** if needed, run `claude` once, `/login` with your Claude Pro/Max account
- [ ] In VS Code: open `Edgewise.code-workspace`, install the recommended extensions when prompted
- [ ] In Obsidian: **Open folder as vault** → `vault/`; Settings → Core plugins → Templates → folder `_templates`
      (optional: install the community **Kanban** plugin to see `Dev Board` as a board)
- [ ] GitHub CLI login once: `brew install gh && gh auth login` (then `run all` creates the private repo)
- [ ] Optional, fewer approval prompts: in Claude Code run `/permissions` and allow `Bash(make *)` and
      `Bash(python -m edgewise *)` yourself. Edgewise doesn't pre-approve anything for you
- [ ] Fill `config/risk.yaml` with your real limits, and broker fees in `config/markets.yaml`
- [ ] Replace placeholder watchlists in `config/markets.yaml`
- [ ] Verify the IDX `VERIFY` items (sessions, tick sizes, ARA/ARB) in `vault/20-Markets/IDX.md`
- [ ] Check your TradingView plan supports webhooks (needed for alerts → forward tester)
- [ ] Later: design the UI and pixel-art bots (`ui/README.md`, `ui/assets/bots/README.md`)
