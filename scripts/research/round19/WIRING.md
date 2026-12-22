# Round 19: putting a reviewed strategy on paper

Goal: the live paper book takes the same trades as the reviewed backtest. Repo root: `.`
(call it R). Read `R/CLAUDE.md`, then your strategy's entry in `survivors.json` here (rule, code path, reviewer's `why`), its lab
code and `review_<lab>/report.md`.

## What you build
- `R/src/edgewise/forwardtest/<module>.py`: the rule as a small module. Port the reviewed calculation unchanged; no new ideas, no tuning.
  Self-contained: nothing imports from `scripts/`. Small fixed data (weights, chosen settings) goes in `R/config/round19/`.
- `R/tests/test_<module>.py`: a parity test and one or two rule tests, offline and under 20 seconds. Keep any fixture under 500 KB in
  `R/tests/fixtures/round19/`. Parity: on real cached data, your module gives the lab's target weights or orders on several past days.
- The settings to trade are the lab's January pick for 2027 (or the plain fixed version where the reviewer says to use it). If the lab
  never made that pick, make it with the lab's own procedure on data to 2026-12-21, and say so.

## The two accounts you plug into (read them first, do not edit them)
- Crypto, a daily book of target weights: `flow_book.py`. Your module gives `target(now) -> pd.Series` of weights by Binance USDT
  perp and `tick(now=None)` calling `fb.tick(now, FILE, target, JUDGE, HALT)`, plus `status()`. `trend_book.py` is the whole
  pattern. A rule that needs stops or intraday entries keeps its own ledger in the same style.
- Stocks: `stock_book.py`. Your module makes a `Book` with `decide(session, ledger) -> orders`; `tick()` and `status()` are one line
  each. Read its docstring: orders are made after the close and filled on the next real bar.

## IDX prices: `idx_panel.py` (built by the leaders agent; the others code against this)
`load(session: pd.Timestamp, sessions: int = 800) -> dict[str, pd.DataFrame]`: keys `open high low close volume div split`, sessions x
Yahoo tickers (`BBCA.JK`), prices as quoted and split-adjusted, dividends apart, all listed stocks, last row = `session`. Also
`"index"`: a one-column frame of ^JKSE closes. It caches on disk under `R/data/cache/idx_panel/` and raises `RuntimeError` when under
90% of recently traded names have the session's bar.

## Rules
- No future data. A live feed that is late, revised or missing raises an error; the account then retries. Never fill a gap with a guess.
- If the rule needs data with no free live source, do not fake it: stop and report exactly what is missing.
- Stop rule, frozen now in the module: `halt_pct` = 1.25 x the reviewer's rebuilt worst fall, rounded, at least 15. `tested` holds the
  REVIEWER'S rebuilt numbers (year_pct, sharpe, max_drawdown_pct, window), not the lab's claim.
- Paper only. Never write in `R/data/portfolio/`, never start the bot or touch port 8000, never run `make api-reload` or the full
  test suite; run your own tests. Never edit `bot.py`, `stock_book.py`, `flow_book.py` or another agent's files: report what you need.
- `R/ui/` and `R/agents/` belong to another tab. Never commit.
- The Mac has 8 GB: load only the columns and dates you need, and start anything heavy through `python heavy.py <command>` in this folder.
- Free public data only. No personal details in requests. Code style: `from __future__ import annotations`, type hints, lines up to 120,
  short docstrings that say why. `R/.venv/bin/ruff check <file>` clean.

## Before you finish
Do one live dry run: call `target(now)` or `decide(session, blank ledger)` with today's real data, without writing a ledger, and time it.

## Report back
Files; the parity result with numbers; what the dry run would hold today; seconds per tick and network calls; anything the live version
does differently from the backtest; what is not checked. Plain and short.

## Second wave: what the first eleven taught (2026-12-22, 23:30)
The first eleven are live. Good patterns to copy: `flow_v2.py` (daily crypto weights), `listing_short.py` (own ledger, late entries, hedge
basket), `us_discount.py` (US stocks, orders at the close), `idx_leaders.py` (IDX). Reuse their loaders and caches before writing one.
- `status()` returns a dict (or a list of dicts, one per account) with at least the keys `flow_book.status` or `stock_book.Book.status` gives,
  plus `tier` ("WIN" or "MOONSHOT") and `venue`. The lead adds the module to `round19.py`; you do not edit it.
- One test must call your real `tick()` with the ledger path moved to `tmp_path` and the network replaced, so that a wrong constant fails there.
- Never load an old session through a shared cache that the live book reads: use your own folder under `data/cache/<module>/`.
- `tick()` runs every 30 seconds on one shared thread. Return at once when nothing is due, and keep a due run under about 2 minutes.
- Models are trained ahead of time and saved under `config/round19/` (small files, no pickles: JSON, npz or LightGBM text). `tick()` never trains.
- Where the reviewer corrected costs or faults, build the corrected version and say so.
- Judge feasibility first. If a strategy cannot run faithfully on free live data, stop on it within a few calls and say exactly what is
  missing; do not build a substitute rule.
