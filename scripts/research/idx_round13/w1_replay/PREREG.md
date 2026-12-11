# W1 PREREG: frozen replay of the 8 IDX hourly v3 strategies, and why the live scan fires nothing

Written 2026-12-11 BEFORE any strategy result was read. Only data facts (coverage, counts of stocks, bars a day) were
looked at. Repo state: HEAD 3e45316 plus the 133 uncommitted files of the working tree (engine, batch, expr and library
as they stand on disk); every number below comes from that tree.

## What is measured (no tuning, no variants, no selection)
Eight specs, frozen as on disk: `strategies/idx-intraday-{abcd-reversal, gap-down-reversal, opening-range-break,
prior-day-high-break, rsi2-snapback, squeeze-release, sweep-reclaim, vwap-reclaim}-v3.yaml`.
Each runs through the official engine, `edgewise.backtest.engine.run`, on the per-stock spec the official intraday batch
builds (`batch.stock_spec(..., "intraday")`: IDX costs from `config/markets.yaml` = buy 0.15% sell 0.25% + ONE TICK of
slippage a fill + lot 100, long only, hard cap 15 sessions and soft stop 5 sessions, both in bars = sessions x the stock's
median bars a day). The only thing added is a mask on `long_entry` (point-in-time universe), applied by replacing the
engine module's `build_signals` name inside my own process. Nothing under `src/` is edited.

## Windows (two, same code path)
- REPLAY (out of sample for frozen rules): Kaggle hourly 2020-04-16 .. 2023-01-06 via `kaggle_bars.hourly`. 6 bars a
  day (09, 10, 11, 13, 14, 15), 15:00 bar = closing print. Pandemic ARB regime, dated source: BEI SK Kep-00023/BEI/03-2020
  (from 2020-03-09): ARB 7%, ARA 35% (Rp 50-200), 25% (200-5,000), 20% (above 5,000); ARB went to 15% on 2023-06-05
  (bisnis.com 2022-12-28, katadata/CNN Indonesia 2023-05-30). The whole replay window sits inside one regime.
- DESIGN (where the rules were tuned): the app's own Yahoo hourly cache, `data/cache/IDX-<CODE>_1h_*.csv`, the file with
  most rows for each stock, 2024-12-03 .. 2026-11-27 (latest cached bar). 7 bars a day. Reads disk only.
- Rates (trades a year) use years from session 60 of the window (350-bar indicators need about 50-58 sessions) to the end.

## Universe (the live rule, rebuilt point-in-time)
Live rule (`screener/scan.py`): `value20` = median traded value of the last 20 completed sessions, keep >= Rp 1 bn, take
the top 60. Rebuilt per session from each window's own hourly bars: value of a session = sum of close x volume over its
hourly bars, `value20` = rolling median over 20 sessions (min 15), a bar on session D reads the row of the session
before D. Stocks with no bar on a session count as zero. Measured caveat: Yahoo's 09:00 bar has volume 0 on most days,
so this measure undercounts real value (median ratio hourly-measure / daily-bar value = 0.72); it is a ranking tool.
- PRIMARY universe A = point-in-time top 60 (live rule). VERDICTS USE A.
- Universe B = every stock with `value20` >= Rp 3.6 bn on this measure (about Rp 5 bn real, the `screener.yaml` hunt floor);
  median 149 stocks a day in replay, 165 in design. Reported beside A.
- Survivorship: replay stocks are those Kaggle scraped in 2020-2023 (delisted names included if scraped); the breadth
  table behind `breadth()` is built from today's listing (`data/breadth.py` states it leans high).

## Trade cleaning
- Drop trades with a split-like jump day (`kaggle_bars.jumps`, > 40% close-to-open) between entry day and exit day
  inclusive. Also counted (not dropped): trades entered within 60 sessions after a jump.
- Auto-rejection: drop a trade whose ENTRY bar is locked at the upper limit (open = high = low >= ARA price of the
  previous close minus one tick); count (not drop) exits on bars locked at the lower limit. Bands as above.

## Metrics per strategy and window (universe A and B)
trades, trades a year, independent entry days, win rate, break-even win rate (|avg loss R| / (avg win R + |avg loss R|)),
mean R, mean net % a trade, share of trades with net >= +3%, profit factor (R), payoff ratio (no target: planned R:R is
"none, 3 ATR stop, trailing exit rule"), demo account (`batch.demo_account`, Rp 100 m, 1% risk a trade, `config/risk.yaml`)
return and max drawdown, by-year (entry year: n, mean R, win%), mean R without the best 5% of stocks (stocks ranked by
total R, at least 1 dropped), mean R and PF at 2x costs, day-clustered bootstrap of mean R (resample entry DAYS, 5,000
draws, seed 13): 5th percentile and share of draws > 0.

## Verdict rule, fixed now
HOLDS (universe A, replay window) = mean R > 0 AND day-clustered bootstrap 5th percentile > 0 AND profit factor >= 1.3 AND
mean R at 2x costs > 0. Otherwise FAILS. One look at the replay window (one run per universe). Also printed, not part of
the lead's HOLDS rule: >= 100 trades, positive without the best 5% of stocks, no single year carrying it, both controls.
No finalists, no cells, nothing is chosen from the results.

## Controls (only for strategies whose replay mean R on A is > 0)
Both are forced-entry runs of the same engine, same exits and costs, 100 seeds, drawn over the whole window (never
the signal's own month).
(a) same stock: for each real trade's stock, as many random bars as it had trades, drawn from that stock's bars where the
"regime" holds. Regime = every long rule that is not the pattern trigger + confluence score >= min_score + universe A.
Triggers: abcd {1,2}; gap-down {1,2}; ORB {2,4}; pdh {0}; rsi2 {1}; squeeze {0,1,2,3}; sweep {0,1}; vwap {1,2} (rule
indices in YAML order). Hour rules, trend filters, ATR floor and the four shared gates are regime.
(b) same timestamp: for each real trade, the same bar time on a random OTHER stock that is in universe A then, has a bar
at that time and whose own regime holds there.
Reported: strategy mean R against control mean R (mean and 5th-95th range over seeds) and the share of seeds >= strategy.

## Part A.2 (clock) and A.1 (inputs)
Every DSL function each spec calls is listed with its dependence on the session clock or bar counts, with one worked
day per family (bars and computed values printed) from each window. Inputs: `breadth(20|50)` reads `data/cache/breadth_idx.csv`
(daily table from the app's daily bars, 2008 on, built from today's listing) so it exists for 2020-2023; no hourly IHSG
and no sector data is read by any of the 8 specs. Windows in bars (35, 70, 140, 350, 200, 120) are NOT rescaled to the
6-bar day: frozen means frozen; the mismatch is listed and its direction stated, not repaired.

## Part B (live scan)
On the app's hourly cache, design window to the latest cached bar, universe A: entry signals (full rules + confluence score
>= 3, the engine's `long_entry`) a month and a week; for the last 30 sessions each rule and the confluence count evaluated
separately: share true, share true when all other rules are true (sole blocker), and a funnel in YAML order. Signals a
week from 2026-10 on. Evaluated through `build_signals` in my own script, never the scan CLI. Live-scan fidelity check: the scan
loads only the last 90 calendar days of hourly bars; the last sessions are re-evaluated on a 90-day window and compared
with the full-history evaluation. BUG CANDIDATES are reported with evidence, nothing is fixed.

## Deviations log
(none yet; each is appended to report.md with its reason)
