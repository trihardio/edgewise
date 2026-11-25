---
type: concept
status: draft
family: Classical
aliases: ['Stochastic', 'Lane stochastic', 'Slow stochastic', 'Fast stochastic', 'Full stochastic', '%K %D', 'Williams %R']
detector: 'edgewise.ta.library:stoch, williams_r (DSL: stoch_k, stoch_d, williams_r)'
tags: [concept, indicators, momentum, oscillator]
source: claude
updated: 2026-11-25
---
# Stochastic Oscillator

## Definition
George Lane's 0 to 100 momentum oscillator. It says where the close sits inside the high-low range of the last `n` bars:
near 0 means the close is near the range low, near 100 means it is near the range high. It measures the position of the
close in a recent range. It does not measure volume or price level.

## Objective detection rule
All values use only closed bars.
- Raw: `raw = 100 * (close - lowest(low, n)) / (highest(high, n) - lowest(low, n))`. NaN when the range is 0.
- **Fast**: `%K = raw`, `%D = SMA(raw, 3)`.
- **Slow**: `%K = SMA(raw, 3)`, `%D = SMA(slow %K, 3)`. Slow %K is the same line as fast %D.
- **Full**: slow with its own lengths `(n, k_smooth, d)`. Common default `(14, 3, 3)`.
- DSL: `stoch_k(14,3,3)` and `stoch_d(14,3,3)` are the slow/full pair (arguments `k, d, smooth`). Fast is
  `stoch_k(14,3,1)` and `stoch_d(14,3,1)` because a 1-bar SMA leaves the raw line alone.
- Oversold turn: `crosses_above(stoch_k(), 20)`. Cross inside the zone: `crosses_above(stoch_k(), stoch_d()) and stoch_k() < 20`.
- With the trend: `... and close > sma(close, 200)`.

## Parameters
| Name | Default | Notes |
|---|---|---|
| k (range length) | 14 | Lane's lookback; StockCharts uses 14 |
| smooth | 3 | 1 = fast, 3 = slow |
| d | 3 | signal line |
| oversold / overbought | 20 / 80 | conventional |

## Variants and where schools disagree
- Names. Some sources call the 3-bar average "%D" of the fast version, others call the smoothed line "slow %K". The
  lines are the same; only the labels differ.
- Lane used %D divergence as his main signal (see Evidence). Retail use leans on 20/80 crosses and %K/%D crosses.
- Range lengths and smoothing differ by platform (14,3,3 vs 20,5,5 vs 5,3,3). There is no right value; every choice is
  a free parameter that a backtest can overfit.

## Relation to RSI, Williams %R and StochRSI
- **Williams %R** is the same line as the fast stochastic with the sign flipped: `%R = -100 * (HH - close) / (HH - LL)
  = fast %K - 100`. In the DSL `williams_r(14)` equals `stoch_k(14,3,1) - 100` exactly. Measured correlation of slow %K
  with %R is 0.91 to 0.92 (the gap is only the 3-bar smoothing).
- **[[RSI]]** measures the ratio of average gains to average losses (Wilder smoothing). The stochastic measures where
  the close is in the range. Different formulas, same idea of "stretched". Measured correlation of RSI(14) with slow %K:
  0.78 to 0.84.
- **[[Stochastic RSI]]** applies the stochastic formula to RSI instead of to price.
- Overlap, measured: 44% to 58% of the bars with StochRSI below 20 also have slow %K below 20; 73% to 84% of slow %K
  below 20 bars also have StochRSI below 20.

## Not the same as "stochastic" in stochastic calculus
Here "stochastic" is only the indicator's name. The oscillator is a fixed formula of past highs, lows and closes: no
random process, no probability model, no drift or volatility. Stochastic calculus (Brownian motion, Itô's lemma,
Black-Scholes) is about modelling prices as random processes. See [[Stochastic Calculus for Trading]] and
[[Itô's Lemma]]. Nothing in this note depends on them.

## Pitfalls
- Overbought is not a sell. In a strong trend the oscillator sits above 80 for long stretches (the StockCharts %R page
  shows Cisco with "numerous overbought readings" during a strong stretch). It is a position-in-range reading, and a
  trend keeps closing near the top of the range.
- Flat range gives 0/0: the library returns NaN, not 0 or 100.
- Signals from 20/80 crosses and %K/%D crosses are frequent and whipsaw (StockCharts, Evidence below).
- No lookahead in the code: `stoch` uses rolling windows ending at the current bar. Covered by the DSL causality test in
  `tests/test_strategy_engine.py`.
- Parameter freedom invites overfitting. Variants tested here are listed in the Measured section.

## Data required
OHLC bars at any timeframe. Needs `high` and `low`, so it is not defined on close-only data.

## Evidence
Each item was read on the page named. Anything not read is marked `(unverified)`.
- Origin and purpose. StockCharts ChartSchool, "Stochastic Oscillator (Fast, Slow, and Full)": George C. Lane developed it
  in the late 1950s; Lane said it "doesn't follow price, it doesn't follow volume ... It follows the speed or the
  momentum of price. As a rule, the momentum changes direction before price." Divergence was his first and most
  important signal. Same page: Fast %D is a 3-day SMA of %K; Slow %K is Fast %K smoothed by a 3-day SMA; Slow %D is a
  3-period SMA of Slow %K; defaults Fast (14,3), Slow (14,3), Full (14,3,3). It also says "Signal line crosses, moves
  below 80, and moves above 20 are frequent and prone to whipsaw". This is a vendor education page, not research.
- Williams %R. StockCharts ChartSchool, "Williams %R": developed by Larry Williams, it is the inverse of the Fast
  Stochastic Oscillator, multiplied by -100, and "the Fast Stochastic Oscillator and Williams %R produce the exact same
  lines, but with different scaling".
- Whether technical rules pay. Park and Irwin, "What do we know about the profitability of technical analysis?",
  Journal of Economic Surveys 21(4), 2007, pp. 786-826 (abstract read on RePEc): of 95 modern studies, 56 found positive
  results, 20 negative and 19 mixed; the authors name data snooping and trading costs as unresolved problems.
  The abstract does not mention the stochastic oscillator specifically.
- Data snooping. Sullivan, Timmermann and White, "Data-snooping, technical trading rule performance, and the
  bootstrap", Journal of Finance 54(5), 1999, pp. 1647-1691 (abstract read at LSE Research Online): they test the
  universe of rules behind Brock, Lakonishok and LeBaron (1992) on 100 years of Dow Jones data while adjusting for
  data snooping. Their headline result was not on the pages I read `(unverified)`. These rules are moving-average and
  breakout rules, not the stochastic.
- I did not find, and did not verify, a peer-reviewed out-of-sample test of the stochastic oscillator alone. Studies
  on Southeast Asian markets and on the Nifty 50 appeared in search results; their full text could not be read
  (PubMed Central returned 403), so their findings are `(unverified)`.

## Measured on Edgewise data (2026-11-25)
Script: `scripts/learn_stochastic.py`, numbers in `vault/10-Strategies/assets/concepts/learn-stochastic.json`. Method,
splits and costs are described in [[Stochastic RSI]]. Results for the stochastic itself:
- Slow stochastic %K crossing above %D with %K below 20 (hypothesis H3), win rate over 10 bars versus all bars, out of
  sample: crypto 1h +0.7 points (CI -3.0 to +4.6), crypto 4h +5.9 (-0.8 to +12.1), crypto 1d -12.6 (-30.0 to +6.4),
  IDX daily +0.7 (-5.3 to +7.2), Nasdaq daily +2.5 (-2.8 to +7.8). Every interval covers 0. In sample the same
  differences are +1.5, +1.1, +7.2, +0.1 and +0.6 points.
- One H3 cell passes the rule: crypto 4h at 20 bars (OOS +9.6 points, CI +3.0 to +16.4; IS only +1.4). It is one of 15
  H3 cells and one of 180 cells overall, where about 4 to 5 are expected to pass by chance; I do not count it.
- State "slow %K below 20" is not better than a random bar either: out-of-sample 10-bar win rate +1.0, +0.1, +1.7,
  +2.4 and +3.6 points on the five groups (all intervals cover 0).
- Verdict: no edge shown for stochastic crosses in oversold. Detail in [[Stochastic RSI]].

## Used by
- Not used by a strategy yet.
- Related: [[Stochastic RSI]], [[RSI]], [[MACD]], [[Mean Reversion Extremes]], [[Indicators]].
