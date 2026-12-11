# Round 13, workstream W5: IDX minute bars. Pre-registration (written 2026-12-11, before any result was read)

Owner: Rassam. Paper only. Common rules: `scripts/research/idx_round13/BRIEF_COMMON.md`.
Data: Kaggle `muamkh/ihsgstockdata` minute bars (`kaggle_bars.minutes`), 2021-11-01 to 2023-01-06, 787 files.
Split (both parts): **design** = entries 2021-11-01 .. 2022-06-30; **holdout** = entries 2022-07-01 .. 2023-01-06.
**One holdout look** per finalist. **At most 2 finalists in Part 1 and at most 2 in Part 2**, named in
`finalists.json` (sha256 recorded in `looks.json`) before the look. Nothing in the holdout is read before then.

## Market rules of the window (dated sources)
- Hours (measured on the bars, loader docstring): continuous trading 09:00-11:29 and 13:30 to about 14:49 Jakarta,
  closing-auction print stamped 15:00, post-closing trades at that price to 15:14. Rules are worded session-relative:
  *opening print* = first minute of the day; *session 1* = minutes before the lunch gap (first gap over 20 minutes);
  *session 2* = minutes after it up to the *last continuous minute* = last minute before 15:00 in this data
  (live clock: last minute before the 15:50 pre-closing call); *closing print* = first minute at or after 15:00
  (live: the 16:00 print).
- Ticks: BEI Kep-00023/BEI/04-2016 (config/markets.yaml): <200: 1, <500: 2, <2000: 5, <5000: 10, else 25.
- Auto-rejection: ARB 7% for all prices from 2020-03-09 to 2023-06-04 (market.bisnis.com 2022-06-17 "Ini Alasan BEI
  Pakai Strategi ARB Asimetris 7 Persen Selama Pandemi"; katadata.co.id 2023-03 "BEI Berlakukan Batasan Auto Reject
  Bawah 15% Mulai 5 Juni 2023"). ARA unchanged: 35% (Rp50-200), 25% (>200-5,000), 20% (>5,000). The whole window
  is in this regime. A buy cannot fill in a minute locked at ARA (o=h=l=c at or above ARA); a sell cannot fill in a
  minute locked at ARB.
- Costs (config/markets.yaml): buy 0.15%, sell 0.25%; one tick of slippage on every market, stop, market-on-close and
  time-exit fill; no slippage on a resting limit. 2x costs = fees and slippage ticks doubled.

## Bar sanity (before any rule)
`sanity.py`: per year, over every minute file: rows, days, flat minutes, minutes per day, days without session 2 or
without a closing print, zero-price rows, minute volume vs the app's daily volume, and the raw-to-adjusted ratio
k(d) = app daily close / minute closing print: day-to-day changes of k over 0.5% (dividends, splits), and the share
of days whose app daily high/low match the minute high/low times k within one tick.

## Part 1: entry variants for the daily strategies on the true intraday path
**Trades.** The seven alive daily strategies (`idx-52w-high-hold-v10`, `idx-52w-high-hold-alt-v4`,
`idx-calm-uptrend-v5` enter on a buy stop one tick above the signal bar's high, live 2 sessions;
`idx-elliott-wave3-swing-v11`, `idx-near-high-squeeze-release-momentum`, `idx-turtle-breakout-sweep`,
`idx-foreign-accumulation` enter at the next open). One official engine pass per stock exactly as round 12's
`collect.py` (round 6 universe and daily bars 2009-01-01..2026-11-28, `batch.stock_spec` swing mode, pump filter,
`engine.run`, default costs = 1 tick). Kept: trades whose engine entry date is in the window, on stocks with minute
bars. Dropped and counted: no minutes on the signal or trigger day, the trigger not visible in the minutes, k
changing more than 0.5% between the signal day and the last day a variant uses (dividend/split inside the entry
window), and trades whose span (signal day to exit) includes a split-like jump (`kaggle_bars.jumps`, 40%).
**Price levels.** All intraday prices are raw (minute) prices on the raw tick grid; a fill converts to the app's
adjusted scale with that day's k. The trigger of a buy stop is raw signal-day high + 1 raw tick.
**Stop convention.** The strategies set the stop at a fixed distance below the fill (3 ATR(14) of the signal bar;
`engine.run` keeps the signal's distance for buy stops and market opens). Variants keep that distance from their own
fill, so a lower fill also lowers the stop; R is in units of that same distance, so R is comparable across variants.
Report-only, not decided on: the same with the stop price held at the baseline's stop.
**Exit replay.** `replay()` re-runs the engine's exit logic on the daily bars (stop and gap stop, exit rule at the next
open, hard and soft time stops, break-even at 2R, the 4R partial), with the fill day's path after the fill taken from
the minutes. It is first reconciled against `engine.run`: with the engine's own fill and the engine's fill-bar rule it
must give the engine's R on every trade (gap reported; the partial's lot rounding is the only allowed difference).
**Reference price L:** buy-stop strategies: the trigger (raw signal high + 1 tick); next-open strategies: the opening
print. **Trigger minute m\*:** first minute of the fill day whose high reaches the trigger (opening print for the
next-open strategies).

The six entries (V0 is the comparison; V1-V5 are the variants):
- **V0 baseline:** buy stop = max(open of m\*, L) + 1 tick; next-open = opening print + 1 tick.
- **V1 retest limit:** after m\*, a buy limit at L to the end of the fill day (closing print included). Fills at
  min(open, L) on the first later minute whose low is at least one tick below L. Else no trade.
- **V2 retest limit + close fallback:** V1; if unfilled, buy at the closing print + 1 tick.
- **V3 VWAP limit:** after m\*, a buy limit at the session VWAP of the minutes already closed (typical price x volume,
  rounded down to the tick), re-priced each minute, to the end of the day; same fill rule. Else no trade.
- **V4 close hold:** if the last continuous minute closes at or above L, buy at the closing print + 1 tick. Else no
  trade. (Trigger at the closing print itself: fill there + 1 tick.)
- **V5 next-morning limit:** on the session after the fill day, a buy limit at the fill day's closing print for the
  first 15 minutes (the opening print fills it if at or below); else buy at market at the 15-minute mark (the next
  minute's open + 1 tick). Cancelled (no trade) when the strategy's exit rule fired at the fill day's close.
Per variant: fill rate, entry change in raw ticks and in R, final R and net % (unfilled = 0R in the per-signal mean),
win rate with break-even win rate, profit factor, runners (baseline trades with MFE at least +4R) the variant misses.

**Decision unit.** The seven strategies pooled (per-strategy numbers shown, not decided on). Paired statistic: per
signal, variant R minus V0 R (unfilled = 0), bootstrap clustered by the baseline entry day, 5,000 resamples.
**Controls (Part 1, adapted to a paired entry test).** (a) Random-minute fill: the same signal filled at a uniformly
random minute after m\* on the same day at its open + 1 tick, 200 draws. (b) Matched random skip: the baseline fill
on a random subset of signals with the variant's fill rate (others 0R), 200 draws. (The brief's "same timestamp on a
random other symbol" has no meaning for an entry rule on a given signal; (b) tests the selection instead.)
**Design choice of finalists:** a variant is eligible when, on the design set, its paired mean delta > 0 with
bootstrap 5th percentile > 0. At most 2, ranked by the 5th percentile. None eligible = no holdout look.
**Pass (holdout, one look):** paired mean delta > 0 and day-clustered bootstrap 5th percentile > 0; the variant's own
filled trades profit factor >= 1.3 and per-signal mean R > 0; delta > 0 at 2x costs; delta > 0 without the 5% of
symbols with the largest delta sum; delta > 0 without the best calendar month (the holdout is one half-year, so
"no single year" is read per month); the variant's per-signal mean R above the 95th percentile of both controls;
at least 100 holdout signals (pooled) or the shortfall stated.

## Part 2: sub-hourly intraday families (long only)
**Universe U(d):** stocks whose mean daily value traded (sum of minute close x volume, raw Rp) over the 20 sessions
before d is at least **Rp 10 bn** (twice the live scan's Rp 5 bn floor) and whose prior close is at least Rp 100.
Survivorship: the Kaggle list is the 2023 listing; names delisted before then are missing.
**Bars.** Signals read 5-minute bars (decision at a bar's close) and session aggregates; fills and exits are simulated
on the 1-minute path (more honest than the 5-minute bar; a same-minute stop and target counts as the stop).
Stops and targets are on the raw tick grid (stop rounded down, target rounded up). Target = resting sell limit, fills
when a minute's high is at least one tick above it, at max(open, target); stop = market, fills at min(open, stop) - 1
tick; time exit at market - 1 tick. ARA/ARB locks block fills as above.

- **F1 BSJP (buy the strong close, sell the next morning).** Who is forced or slow: retail buyers who see the day's
  leaders on their screens after the close buy at the next opening call, so a holder from the close sells into that
  queue. Decision at the last continuous minute of day d: in U(d), price up at least **X%** from the prior closing
  print, in the top 10% of the day's range, not at ARA. Entry cells: **(a)** market-on-close at the closing print +
  1 tick; **(b)** a limit at the last continuous price, filled only if the closing print is at least one tick below
  it. Exit on d+1: stop = fill - 2%, target = fill + 4% (planned 2R), else market at the end of session 1.
  Cells: X in {3, 5} x entry {a, b} = 4.
- **F2 Closing-print markdown reversal.** Who is forced or slow: end-of-day sellers (margin calls, fund outflows,
  benchmark-at-close orders) hit a one-price call auction that no continuous-market liquidity smooths; the next
  session's continuous market returns toward the pre-auction price. In U(d): a buy limit into the closing call at the
  last continuous price minus **m** ticks, filled at the closing print only when the print is at least one tick below
  the limit (so the markdown is at least m+1 ticks). Exit on d+1: target = the last continuous price of d, stop =
  fill - (target - fill)/2 (planned 2R), else market at the end of session 1. Cells: m in {1, 3} x regime
  {none, prior daily close above its 20-session mean close} = 4.
- **F3 Session-2 VWAP reload.** Who is forced or slow: lunch-break profit taking hits the session-2 open, while
  institutions working a full-day VWAP order in a session-1 leader keep buying through session 2. At the end of
  session 1 of day d: in U(d), session-1 close up at least **Y%** from the prior closing print and in the top 25% of
  session 1's range, not at ARA. Entry: a buy limit at session 1's VWAP (rounded down to the tick) for the first 60
  minutes of session 2. Stop = fill - x, x = max(2 ticks, half of (session-1 high - VWAP)); target = fill + 2x.
  Exit cells: **(c)** at the closing print of d (market-on-close - 1 tick) or **(n)** at the end of session 1 of d+1.
  Cells: Y in {2, 4} x exit {c, n} = 4.
12 cells in all. A stock takes at most one open trade per family cell at a time.

**Controls (Part 2).** Each control trade copies the real trade's session-relative entry time, its stop and target
distances in %, and its time exit, and enters at market (+1 tick): (a) the same symbol on a random other day where
it was in U(d) and inside the cell's regime filter (F2 regime cells), drawn across the whole window except the
signal's own month; (b) the same day on a random other symbol in U(d). 200 draws each; the cell must beat the 95th
percentile of both controls' mean R.
**Report per cell:** trades, trades a month, win rate and break-even win rate, mean R, mean net %, share of trades
reaching +3% net, planned reward:risk, profit factor, max drawdown of a demo account risking 1% a trade (trades in
time order), by month and by year, without the best 5% of symbols, at 2x costs.
**Design choice of finalists:** eligible when design mean R > 0 with day-clustered bootstrap 5th percentile > 0,
profit factor >= 1.3, at least 60 design trades. At most 2 over all 12 cells, ranked by the 5th percentile.
**Pass (holdout, one look):** brief rule 9: mean R > 0 with day-clustered bootstrap 5th percentile > 0; PF >= 1.3;
>= 100 holdout trades or the shortfall stated; positive at 2x costs; positive without the best 5% of symbols;
positive without the best month; mean R above the 95th percentile of both controls. Targets reported, never forced:
win rate > 60%, planned R:R >= 2, mean net >= 3% a trade.
**Live feasibility** is stated for each finalist (Yahoo 5m/15m bars, about 60 days, normal clock with the 16:00
closing bar; Yahoo's minute closing print and the last continuous price must be separable).
