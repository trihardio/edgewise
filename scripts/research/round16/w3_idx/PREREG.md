# Round 16, W3 (IDX): pre-registration, parts A, B and D

Written 2026-12-22, before any return below was computed. Part C gets its own file (`PREREG_C.md`, hashed before any
Part C result) once the two scout files have been read. Read before writing: round 16 `BRIEF.md`, round 15 `BRIEF.md`
(Method, Pass rule), round 14 `BRIEF_COMMON.md`, round 14.5 `BRIEF.md` and `a_idx/` (`run_engine.py`, `book.py`), round
15 `w5_other_existing/` (hourly harness, daily floor report), Decision Log D-187, D-190, D-193, D-196, `scan.py`
(`evaluate`, `rank`, `MIN_SHARE` 0.7), `bot.py` `candidates()`, `config/screener.yaml -> forward_bot.idx`, the 16 IDX
YAMLs the scan runs (out/conditions.txt), and `data/portfolio/paper.json` (read-only: 22 closed IDX trades, 1 win,
-18.33R; 17 intraday closed -16.3R, 5 swing closed -2.04R; 44 of 45 trades are `near_miss`, 0 fired).

## Data and engine
- Daily: round 14 W1 panel (`round14/w1_idx_bear/cache/panel.parquet`, 838 stocks, Yahoo 2000-03-30..2026-12-11,
  split and dividend adjusted, delisted stocks missing = survivorship the data cannot remove). Bar sanity as W1 found it
  (opens copied from closes on many 2006-2014 bars). Breadth from `data/cache/breadth_idx.csv` (breadth50 from
  2008-03-18; before it `breadth(50) > x` is False, so design-period shares of breadth rules are lower: reported).
- Hourly: round 13 W1 loaders (`idx_round13/w1_replay/w1_common.py`): Kaggle 2020-04-16..2023-01-06 and the app cache
  2024-12-03..2026-11-27, every code with bars (no top-60 cap: D-193's universe), point-in-time median 20-session value.
- Engine: `edgewise.backtest.engine.run` through W1's patched `build_signals` (`run_gated(forced=mask)`), on
  `batch.stock_spec` (IDX costs: buy 0.15%, sell 0.25%, one tick a fill, lots of 100; swing cap 126 / soft 105 daily
  bars as official batches; intraday cap 15 sessions / soft 5 in bars). 2x = `Costs.scaled(2)`. `regime("idx")` pinned
  to `round14/regimes_idx.csv` (W1 `prime_regime`). ARA/ARB: daily trades whose entry bar is locked at the upper limit
  are dropped; an exit on a lower-limit-locked bar is moved to the next unlocked open (round 15 W5's rule).

## Part A: the near-miss bleed on history, as the live path runs it (a measurement, not a version)
- Strategies: the 8 daily (v10, Alt v4, Calm v5, Elliott v11, Foreign Accumulation, Near-High Squeeze, Turtle,
  Recovery Leaders) and the 8 hourly v3 rules the scan runs today.
- Per bar and strategy: `share` = met / (rules + confluences) exactly as `scan.evaluate`; `fired` = `long_entry`;
  valid plan = finite stop distance > 0 and < close. Universe = the stock traded that bar (volume > 0) and on some
  session of the last 20 (scan `_universe`).
- Near-miss (NM) bar = in universe, valid plan, share >= 0.7, not fired. Bought at the next bar's open (market, also
  for buy-stop strategies: `entry.stop` removed), with the strategy's own stop distance, target, exit rule, time stops.
- Each missing condition is classed (out/conditions.txt): GATE = `regime(...)` terms (incl. Recovery Leaders'
  `lowest(regime, 40) < 0`), `breadth(...)` terms, the Rp 12 bn liquidity confluence; TRIGGER = the event that defines
  the entry (52w/Alt/RL `close > year_high`; Calm `crosses_above(close, ma20)`; Elliott `bos_up(5)` and `wave2`; FA
  `acc` and `not prev(acc, 1)`; NH Squeeze `released`; Turtle `turtle`; hourly: ABCD `abcd(...)` and `close > open`,
  gap-down `hour == 10`, `gap_pct`, `close > day_open`; ORB `close > or_high` and both `hour` terms; PDH
  `crosses_above(close, y_high)` and `hour`; RSI2 `rsi2 < 8` and `hour`; squeeze `prev(sq, 1) > 0`, `sq < 1`,
  `close > bb_up`; sweep `low < y_low`, `close > y_low`; VWAP `hour`, `prev(close,1) < prev(vw,1)`, `close > vw`);
  CONFLUENCE = everything else (trend, volatility, volume filters and the weighted confluences).
- Classes (one per trade): F fired; NC missing only confluences; NG missing a gate, trigger met (sub-cell: gate only);
  NT missing the trigger, no gate missing; NGT missing both.
- Two selections: (1) every NM bar each strategy's engine run takes (one position a strategy and stock); (2) the live
  path: per stock and scan bar, fired rows first; a stock with a fired row gets no NM; else its first row by (strategy
  grade as the scan lists it, then share, then scan order); one open position a stock across all classes.
- Random control: per strategy and stock, forced entries on universe bars with a valid plan, Bernoulli p = 0.03 daily,
  0.01 hourly, seed 16, same exits. A class's control = mean over its trades of the same-strategy, same-session random
  mean R (sessions without a random trade dropped and counted).
- Report per class: trades, sessions, win rate with break-even win rate, mean R at 1x / 2x, PF, inside bull / mixed /
  bear (label of the signal session; hourly: the last session before the bar's day), per liquidity band (median
  20-session value < Rp 1 bn, 1-5 bn, 5-12 bn, >= 12 bn), design (daily before 2018-01-01; hourly Kaggle 2020-23) and
  validation (daily 2018-01-01 on; hourly app 2024-12..2026-11).
- Rule for the scan and bot, fixed now: a NM class may be bought by the bot (or listed as a pick) only if on design it
  has >= 100 trades, mean R > 0 at 2x costs, PF >= 1.1 and beats its same-session random control by >= 0.05R; then one
  validation read: mean R > 0 at 1x and 2x and above its random control. To be bought in a bear label the class must
  also be > 0R at 2x inside bear on both windows. Stocks under Rp 1 bn a day stay in the bot's universe only if both F
  and NM trades in that band are > 0R at 2x on both windows (the backtests already call those fills unbelievable).
  If nothing qualifies: `near_miss` off, and the Screener/Brief label unfired rows as "not a trade".

## Part B: faster regime-turn labels (3 versions)
- The live book = the 7 daily rules with `regime("idx") > 0` in their YAMLs (D-190), run through W1's
  `regime_table.run_stock` (Rp 5 bn floor and pump filter, as round 14.5), plus Recovery Leaders reported unchanged.
- Each version pins `regime("idx")` to +1 on sessions where the shared label is bull OR the turn state is on, else -1
  (Recovery Leaders keeps the shared label). Turn states (IHSG = `regimes_idx.csv` close; volume is not used: Yahoo
  ^JKSE volume is not trusted; this is a price-only follow-through):
  - B1 follow-through day (O'Neil, price only): a rally attempt starts on the first up close after a 20-session closing
    low; on day 4-10 of the attempt a close up >= 1.2% with the attempt's low unbroken = FTD; on from the FTD session
    until a close below the attempt's low or 60 sessions.
  - B2 breadth thrust: `above20` (share of stocks above their 20-day average) rises from <= 0.25 to >= 0.60 within 10
    sessions; on for 60 sessions or until IHSG closes below its close on the thrust's start session.
  - B3 washout reclaim: IHSG was >= 15% below its 252-session closing high at some session in the last 60, and has now
    closed above its 50-session average on 2 sessions in a row; on while the close stays above the 50-session average.
- Nearest failed parents: G3-FAST (round 14.5, a faster bear label: design +135% vs +221%), the D20/D60 recovery
  cells, D1. What is new: these switch ON only after a measured turn event, they never switch the bull label off.
- Choice on design (signals 2002-2017; B2 2008-2017 since breadth starts then) only: adopt a version if its book beats
  the G2 book at 1x and 2x costs (demo Rp 100 m, 1% risk, risk.yaml limits, one position a stock, median of 200
  same-day reorderings) with max drawdown no deeper than G2's + 1 pp, and its extra trades (turn-on, non-bull sessions)
  are > 0R at 2x. Then one validation read (2018-01-01..2026-12-11) of every version, adopted or not, with the bear
  episodes.

## Part D: low timeframe arithmetic (no versions)
Fees (buy 0.15%, sell 0.25%), the tick table, one tick slippage a side, against the median 1h and daily high-low range
and median |close-to-close| move of the liquid universe (median value20 >= Rp 5 bn) by tick band, 2024-26 hourly and
2023-26 daily. A band or tier is named as an open idea only if the round trip is under 25% of the median 1h range.

## Version budget
Part A: 0 (measurement of the live path, nothing tuned). Part B: 3. Part C: at most 37, in `PREREG_C.md`.
