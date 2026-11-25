---
type: strategy
status: spec
market: idx
symbols: [IDX:BBCA, IDX:BBRI, IDX:BMRI, IDX:TLKM, IDX:ASII]
timeframe: 1d
yaml: strategies/idx-elliott-abc-pullback.yaml
tags: [strategy, swing, idx, elliott, harmonic, abcd]
source: claude
updated: 2026-11-25
---
# IDX Elliott ABC Pullback

Built 2026-11-25 for Rassam to refine (he asked for strategies from Elliott waves, AB=CD and the other learned concepts, with targets of at least 3-5% a trade intraday and 10-15% swing). Concepts: [[Elliott Wave]], [[Harmonic Patterns]], [[Candlestick Patterns]], [[Fibonacci Retracement]].
Strategy Tester: grouped under IDX stocks. Long only, daily bars, swing target +15%.

## Hypothesis
In an uptrend a correction often runs as three legs, A-B-C, with C as long as A. In harmonic terms that is AB=CD. Buy where
that correction would end and the trend should resume.

## Market fit
IDX stocks on the daily chart. A swing needs 10-15% or more, so the target is +15%, more than 10 times the 1.3% round-trip
cost on IDX ([[IDX]]). Buying a pullback inside an uptrend also fits a long-only market, because IDX retail cannot short.
It is meant for the whole exchange ("All IDX" in the tester).

## Rules (signal on bar close, fill at next open)
- Zone: `abcd('bull', 5)`. The bar trades into the AB=CD zone of the last three confirmed 5-bar swings. C has retraced
  0.382 to 0.886 of AB, and D sits at 1.0 to 1.272 times AB beyond C.
- Trend filter: `sma(close,50) > sma(close,200)`.
- Turn up: `close > open`.
- Score only (does not gate, `min_score: 0`): a bullish engulfing or a hammer candle.
- Stop: 2.5 ATR(14). Target: +15%. Time stop: 60 sessions. Long only.
- Risk: 1% of equity per trade, position capped at 20% (`config/risk.yaml`).
- Costs: market (fees, slippage, IDX lot of 100 shares).
- Swings are confirmed pivots, so no lookahead.

## Evidence
- AB=CD has no independent test the vault could find. [[Harmonic Patterns]] lists it as CD = AB, with C retracing 0.382
  to 0.886 of AB and CD 1.13 to 2.618 of BC (Carney). It is the same picture as an [[Elliott Wave]] zigzag whose wave C
  equals wave A.
- The D-042 measure on [[Harmonic Patterns]] covered the nine XABCD patterns, not AB=CD. There, pattern levels turned
  first 7.1 points more often than the same levels without a pattern, but only +0.9 points after 2025-05-31. The
  verdict was: not a signal.
- [[Elliott Wave]]: no published test shows wave counts predict returns. [[Fibonacci Retracement]] on BTC 4h: pullbacks do
  not stop at Fibonacci levels more often than at nearby ratios.
- [[Candlestick Patterns]] on IDX daily (measured 2026-11-25): no bullish pattern beat its comparison, and bullish
  reversal candles did worse near support. So the candle is a score here, not a gate.
- Not measured on IDX stocks as a strategy.

## Status
Not backtested yet. Run it in the Strategy Tester: IDX stocks tab, All IDX, Swing.

## Ideas to refine
Change one thing at a time.
- Target: try +10% against +15%.
- Pivot size `n` in `abcd` (5 now). A larger `n` gives bigger legs and fewer signals.
- Trend filter: swap `ma50 > ma200` for `close > ma200`, or drop it.
- Stop: 2.5 ATR now. Try 2 or 3 ATR.
