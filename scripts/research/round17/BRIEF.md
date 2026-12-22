# Round 17 brief (lead, 2026-12-22)

## Goal
Rassam wants strategies for crypto (intraday and swing, market and limit orders) and Indonesian stocks that make money
on paper and later for real. He is tired of rounds that end in +0.1%. Find where predictive power is larger than cost,
build only there, and show it survives years it was not built on.

## What is already measured (do not redo)
- The forward test did not test the strategies: of 304 closed paper trades, none was a fired entry of a strategy at
  `forward-testing` status. 217 were limit plans with no strategy behind them; 21 of 22 IDX trades were near-misses.
- `edge_map.py`, crypto daily, 2020-23: volatility, spikes and short-term momentum rank coins well (IC -0.11 to -0.16)
  but the mean return spread is about zero: a high win rate paid for by rare huge losers. Taker flow, funding, close
  location and nearness to the 90-day high carry mean return in liquid coins.
- `book.py`: a hedged long/short book on taker flow + funding, Sharpe 1.6 to 2.3 after costs on 2020-23, decaying by
  2023. The lead owns this route (crypto daily, cross-sectional). Do not work on it.

## Method: edge map first, rules second
1. **Map.** Measure which facts known at decision time predict forward returns, in mean AND rank, against cost, by year
   and by liquidity tier. No entry, stop or target yet.
2. **Route tree.** List 4 to 8 routes with the economic reason someone is on the losing side of each trade (forced
   seller, lottery buyer, slow capital, fee payer). Write each in `ROUTES.md` with its kill rule BEFORE running it.
3. **Dead end = step back.** When a route hits its kill rule, write one line on why, return to the last fork, take the
   next. No polishing of dead routes. No sixth variation of an idea whose first five lost.
4. **Build** a rule or book only where the map shows a mean edge of at least 2x round-trip cost.
5. **Combine** weak independent edges in one book before hunting for one perfect entry.

## Rules that keep the result real
- Sealed years stay sealed: load data cut at the seal, so later bars are never in memory. Choose on odd calendar
  quarters, check on even ones, inside design. Then write `FREEZE.md` (exact rule, code hash, expected numbers, pass
  rule), and read the sealed window ONCE. A failed read is reported as failed; the window is then spent.
- Signals use closed bars only; trade at the next bar's open. Prove it: recompute 20 random signals on data truncated
  at the decision bar.
- Costs always in. Crypto a side: taker 0.05% (Bybit 0.055%) + slippage 2 bps majors, 10 bps alts, 100 bps memecoins;
  real funding, and a position opened AT a funding stamp does not receive or pay that stamp. IDX: buy 0.15%, sell
  0.25%, one tick of slippage each way, 100-share lots, no fill on a bar locked at the price limit. Report 1x and 2x.
- Limit orders: filled only when price trades THROUGH the limit by at least one tick; report filled, unfilled and what
  the unfilled ones would have made.
- Controls: random entries matched on coin/stock, side and month; the signal shifted by random days.
- Count every version you run in `versions.csv`. Report the deflated Sharpe ratio (or the best-of-N chance) with it.
- Report mean R or % a trade, win rate BESIDE break-even win rate, trades a year, max drawdown, per year, without the
  best 10 days, and the demo account under `config/risk.yaml`.
- "Nothing passes" with the reason is a valid result. A number you did not measure is not.

## Limits
- Write only inside your own folder `scripts/research/round17/<lab>/`. Do not edit strategies, config, src, vault, or
  anything in `data/`. `data/portfolio/*` is Rassam's live ledger: read-only. No git commits. Do not start or stop the app.
- Mac with 8 GB RAM shared by several labs: at most 2 processes and about 1.2 GB at a time, float32, column subsets.
- Keep each command to about a minute: cache features to parquet once, vectorise, split long work into parts. Longer
  only when a reliable answer needs it; then run it in the background.
- Tool output above about 4 KB is swallowed: print compact tables, write the rest to files.
- Python: `.venv/bin/python` at the repo root. No paid services, no keys, no faked browser headers.
- Do not start subagents.

## Hand back (your final message; also save it as `report.md` in your folder)
Verdict first, in plain words. Then: the route tree with where each died and why; the frozen rule if any, with design,
check and sealed numbers side by side; versions run; what you could not test; file paths. No hype.
