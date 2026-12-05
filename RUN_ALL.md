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
- [x] `make onchain-labels`: download the free GraphSense wallet labels for the Insider screen (D-167), pinned to one commit

## Only you can do these
- [ ] Install **Claude Code** if needed, run `claude` once, `/login` with your Claude Pro/Max account
- [ ] In VS Code: open `Edgewise.code-workspace`, install the recommended extensions when prompted
- [ ] In Obsidian: **Open folder as vault** → `vault/`; Settings → Core plugins → Templates → folder `_templates`
      (optional: install the community **Kanban** plugin to see `Dev Board` as a board)
- [ ] GitHub CLI login once: `brew install gh && gh auth login` (then `run all` creates the private repo)
- [ ] Optional, fewer approval prompts: in Claude Code run `/permissions` and allow `Bash(make *)` and
      `Bash(python -m edgewise *)` yourself. Edgewise doesn't pre-approve anything for you
- [x] Always-on API (D-158): System Settings → Privacy & Security → Full Disk Access → **+** → Cmd+Shift+G →
      `/Library/Developer/CommandLineTools/usr/bin/make` → Open, switch it on. The `make api-service` agent then starts
      within 10 s and stays up with VS Code closed
- [ ] Fill `config/risk.yaml` with your real limits, and broker fees in `config/markets.yaml`
- [ ] Binance read-only API key for paper leverage (D-108): Binance → API Management → create a key with only
      **Enable Reading** ticked (no trading, no withdrawals), then put `BINANCE_API_KEY` and `BINANCE_API_SECRET` in `.env`.
      Until then crypto paper trades cap at 3× (`config/risk.yaml`)
- [ ] Optional, better exchange labels on the Insider screen (D-167): binance.com → Proof of Reserves → download the
      wallet address list (needs your login), save it as `data/onchain/labels/binance.csv`. Any `.csv`, `.tsv` or `.txt`
      in that folder labels its addresses with the exchange named by the file
- [x] LSE Data key, free (D-170; set 2026-12-06): live US, forex and futures prices, US options with IV and Greeks, macro series.
      Sign up at https://londonstrategicedge.com/data, put `LSE_API_KEY=...` in `.env`, then `make api-reload`.
      Check: `GET /api/live/status` shows `"lse": true`. Personal use only, no redistribution. Without it every page
      stays on Yahoo and Binance and says so
- [ ] Replace placeholder watchlists in `config/markets.yaml`
- [ ] Verify the IDX `VERIFY` items (sessions, tick sizes, ARA/ARB) in `vault/20-Markets/IDX.md`
- [ ] Check your TradingView plan supports webhooks (needed for alerts → forward tester)
- [ ] Later: design the UI and pixel-art bots (`ui/README.md`, `ui/assets/bots/README.md`)
