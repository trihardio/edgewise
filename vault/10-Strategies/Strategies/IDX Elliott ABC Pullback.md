---
type: strategy
status: rejected
market: idx
symbols: [IDX:BBCA, IDX:BBRI, IDX:BMRI, IDX:TLKM, IDX:ASII]
timeframe: 1d
yaml: strategies/idx-elliott-abc-pullback-v2.yaml
tags: [strategy, swing, idx, elliott, harmonic, abcd]
source: claude
updated: 2026-11-26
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

## v2 (2026-11-26): re-concept for IDX (D-076)
- 2026-11-26 · v2 · the trigger is kept; around it: three reasons must all hold (uptrend, bar closes up, breadth over 50%), 3 ATR stop, no target, 40-session hold. Why: [[2026-11-26 Why known setups fail on IDX]]
  (the market's breadth decides whether a long entry pays; tight stops and fixed targets sell IDX's few large winners).
- v1 archived (Tester archive, restorable). All IDX (838 stocks), swing, junk filter on, OOS = last 30% of each stock.

| Version | Job | OOS trades | Win % | Exp R (OOS / IS) | PF | Pooled DD | Pooled return | MC median | Demo account | 2x costs R | Gates | Grade |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v1 | `cb3fd3b174b0` | 323 | 43.7 | -0.154 / -0.053 | 0.73 | 47.4% | -40.3% | -40.6% | -3.4% | -0.149 | 1/6 | F |
| v2 | `572d5ae69641` | 77 | 28.6 | 0.226 / 0.179 | 1.36 | 18.0% | +15.6% | +13.5% | +15.3% | 0.147 | 5/6 | C |

What we learned (v2):
- Demo account -3.4% → +15.3% (drawdown 15.5% → 4.8%); out-of-sample expectancy -0.154R → 0.226R on 323 → 77 trades; grade F → C.
- Failed gates now: min_trades. By entry year: 2024 0.79R (7), 2025 0.48R (52), 2026 -0.72R (18).
- Only 77 out-of-sample trades: the market filter keeps it out of a falling market, so the sample is thin. Read the grade with that in mind.
- Candidate only: the design was chosen with out-of-sample results in view (see the research note). No forward test yet. Tick size not modelled.

## Round 6: long window and a clean holdout (2026-11-28)
Source: [[2026-11-28 IDX strategies round 6, long window]]. v2 on the 2009-2017 holdout: 54 trades, -0.32R, demo -11.5% (2015-2017: 34 trades at
-0.52R). The pattern needs a real open, so it barely fires before 2015. Holdout batch F; whole-window grade D (was C on
the 2018 window). Fails on the clean data: recommend reject.
