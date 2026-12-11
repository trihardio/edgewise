# Round 13: rules every workstream follows (written by the lead, 2026-12-11)

Repo: `.`. Python: `.venv/bin/python`. Owner: Rassam. Paper trading only.

## What Rassam asked (2026-12-11, his words)
"another round of improving strategies, backtest, learning from closed trades and current positions. i want: higher RR
per trade; better entries at lower prices; intraday picks. this is a must. you must both improve the current ones, make
new ones; overall improve all strategies so when forward test it makes profit; high Winrate on all strategies; focus on
idx and crypto."

Twelve earlier rounds found almost nothing new and most data windows are spent (already looked at). These asks are
targets, never labels: a result is reported as measured, and "nothing passed" is a valid result. Do not rerun what a
note already tested unless you bring new data.

His definitions: "intraday" = a hold of minutes to a couple of days (hard cap 15 sessions on IDX); the bar for a
short-hold IDX trade is 3-5% net a trade; IDX is long only; crypto is long or short with planned reward:risk of at
least 2R. Strategy bar: win rate above 60% and grade B or better, never by starving trades (show trades a year and the
break-even win rate beside every win rate).

## State of the forward test (read from the ledger and the bots, 2026-12-11)
- IDX paper account: 0 closed trades, 1 open. The IDX bot's scans (8 hourly strategies × 60 stocks, 7 daily × 259
  stocks) fired 0 setups on every check on 2026-12-08 and 12-09. IHSG fell from 6,018 (2026-10-02) to 5,263
  (2026-11-27). A long-only rule that can fire in a falling or sideways market is worth more than another uptrend rule.
- Crypto paper account: 270 closed trades, −0.66% realized. No crypto intraday strategy is live.

## Tooling quirks
- Any single command output over about 4 KB is swallowed. Write results to files, print short summaries, read files
  with line limits.
- pandas here is 3.x: the bar index is `datetime64[us, UTC]`; never divide an int64 timestamp by 10**9, convert with
  an explicit unit.
- Do NOT spawn other agents.

## Method (fixed)
1. **Pre-register before reading any result**: `PREREG.md` in your own folder: families, cells, windows, the pass
   rule, the number of holdout looks, the finalists cap. Later changes are logged as deviations, never silently made.
2. **Bar sanity first** on every source (flat bars, zero volumes, zero opens, gaps, by year). A zero field is not
   "did not trade". A cached file can be a stored API refusal: check the payload.
3. **No lookahead.** A signal uses only bars closed at decision time; entry is the next bar's open, or a declared
   resting order with an honest fill rule (a limit fills only when price trades THROUGH it by a tick; a stop fills at
   the stop plus slippage, a gap through it fills at the open). Swing points need their confirmation bars.
4. **Costs.** IDX: fees from `config/markets.yaml`, ONE TICK of slippage per fill by price band
   (`edgewise.backtest.engine.Costs.slip`), lot 100, tick rounding, auto-rejection locks (no buy fill in a bar locked
   at the upper limit, no sell fill locked at the lower limit; find the band module with `grep -rn "ARA" src/` and
   verify the band regime of your window from a dated source, do not trust memory). Crypto: perp taker fees and
   slippage from config, actual funding across stamps. Always also report at 2x costs.
5. **Prefer the official engine** (`edgewise.backtest.engine.run(spec, df, symbol, costs=...)`, specs as YAML in your
   own folder, DSL in `docs/strategy-dsl.md`). If you write a simulator, reconcile it against the engine on one
   existing strategy first and report the gap.
6. **Controls, both**: (a) random bars/days of the same symbol inside the rule's own regime filter; (b) the same
   timestamp on a random other eligible symbol. Random entries drawn from the signal's own month are biased; do not use
   them. Count independent event DAYS, not trades; cluster the bootstrap by day.
7. **Universe = what the live scan trades.** Point-in-time liquidity (trailing median value traded), state the floor,
   state the survivorship caveat. Check any name filter against the real list and count what it drops.
8. **Report per cell**: trades, trades a year (or a month), win rate AND break-even win rate, mean R, mean net % a
   trade, share of trades reaching +3% net (IDX), planned reward:risk, profit factor, max drawdown of a demo account
   under `config/risk.yaml` (1% risk a trade), a by-year table, the result without the best 5% of symbols (crypto:
   without the best 3 coins and the best 10 days), the result at 2x costs.
9. **Pass rule** (yours may be stricter, never looser; write it in the prereg): holdout mean R > 0 with the
   day-clustered bootstrap 5th percentile > 0; profit factor ≥ 1.3; ≥ 100 holdout trades or say why fewer; positive at
   2x costs; positive without its best symbols; no single year carries it; beats both controls. Targets to report
   truthfully and never force: win rate > 60%, planned reward:risk ≥ 2, IDX mean net ≥ 3% a trade.
10. If a result looks too good, assume a bug first (date alignment, entering on the bar you signal on, survivorship,
    price-adjustment artifacts, a filter that reads the future) and hunt it before reporting.

## Hard limits
- Write ONLY inside your own folders (named in your brief). Never edit `src/`, `strategies/`, `config/`, `vault/`,
  `tests/`, `ui/`, `data/portfolio/`, or any live log directly under `data/`. The lead wires survivors.
- Shared, read-only for you: `scripts/research/idx_round13/kaggle_bars.py`, `fetch_kaggle.py`, this file, and
  `data/cache/kaggle_ihsg/`. If you find a bug in the loader, report it in your hand-back and work around it in your
  own folder.
- No git command that changes state. No `make agent`, no bot Play, no servers, no `make api-reload`. Do not kill a
  process you did not start. Do not run the live screener scan CLI (it writes the app's caches); evaluate rules
  through the engine or the DSL in your own script.
- Free and public data only. No logins, no account creation, no API keys. A source that refuses scripts gets an open
  alternative, never a faked browser. Be polite to public APIs (sleep, cache, check the payload before caching).

## The new IDX intraday data (measured by the lead; details in `kaggle_bars.py`'s docstring)
Kaggle `muamkh/ihsgstockdata` (Yahoo-sourced, CC BY-NC 4.0), in `data/cache/kaggle_ihsg/`:
- `hourly/` 800 stocks, 2020-04-16 to 2023-01-06. `minutes/` 2021-11-01 to 2023-01-06. `DaftarSaham.csv` = the list
  with listing dates, boards, sectors. No round has ever read these bars: the app's own hourly cache starts 2024-12-03.
- Load with `kaggle_bars.hourly(code)`, `minutes(code)`, `resample(minute_bars, "15min")`, `jumps(bars)`. The loader
  returns the app's bar shape (UTC index, bar stamped at its start), drops grid filler and bad prints.
- Pandemic trading hours over the whole window: trades 09:00-11:29 and 13:30 to about 14:49 Jakarta, closing print in
  the 15:00 bar (flat on 84% of bars). At most 6 hourly bars a day (09, 10, 11, 13, 14, 15). The app's live bars
  (2024-12 on) have a 16:00 closing bar and 7 bars a day. Word rules session-relative (first bar, last bar before the
  close), and check how any DSL session function behaves under both clocks.
- The 09:00 hourly bar has volume 0 on 79% of bars (a Yahoo quirk the live cache shares: 91% on BBCA). Never build a
  rule on the 09:00 bar's volume.
- Prices are split-adjusted as of the scraper's pull and not dividend-adjusted; the app's daily bars are adjusted for
  both. 24 stocks show split-like day gaps (`data/results/research/idx_round13/audit_hourly.json` → `jumps`): drop
  trades that span one. To join with the app's daily bars use the same-day close ratio.
- Complete since 2026-12-11 08:40 UTC: 806 hourly and 787 minute files (the files that first returned 404 came on a
  retry). 2 hourly files hold no traded bar (PLAS, SCPI). `audit_hourly.json` was written before the last 6 hourly
  files (PYFA, PZZA, RAFI, RAJA, RALS, RANC) arrived: call `kaggle_bars.jumps()` yourself for those.

## Hand-back
Your final message (≤ 1,500 words), also saved as `report.md` in your own scripts folder:
1. What earlier notes already tested for your scope (a compact novelty table).
2. What you ran, with the prereg path.
3. Numbers per family or strategy: design, validation, holdout, by-year, controls; verdict PASS or FAIL against the
   prereg.
4. For a PASS: the exact rule in words (entry, stop, targets, exits, universe, filters, timeframe), precise enough to
   write a strategy YAML, and how a live scan detects it from free data.
5. What was not tested and why. 6. Every deviation from the prereg. 7. File list.
