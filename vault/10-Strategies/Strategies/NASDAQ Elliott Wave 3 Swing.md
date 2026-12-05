---
type: strategy
status: spec
market: us
symbols: [NASDAQ:AAPL, NASDAQ:MSFT, NASDAQ:NVDA, NASDAQ:AMZN, NASDAQ:GOOGL]
timeframe: 1d
yaml: strategies/nasdaq-elliott-wave3-swing.yaml
tags: [strategy, elliott, fibonacci, trend, nasdaq]
source: claude
updated: 2026-11-25
---
# NASDAQ Elliott Wave 3 Swing

Built 2026-11-25 for Rassam to refine (he asked for strategies from Elliott waves, AB=CD and the other learned concepts, with targets of at least 3-5% a trade intraday and 10-15% swing). Concepts: [[Elliott Wave]], [[Fibonacci Retracement]].
It uses the same wave-2 to wave-3 structure as the IDX version (`strategies/idx-elliott-wave3-swing.yaml`).

## Hypothesis
A stock in an uptrend pulls back 50% to 78.6% of its last up-leg (the Elliott "wave 2"). Then it closes above the last
swing high (the start of "wave 3"). Buying that break catches the next leg. The target is +15%, the top of Rassam's swing
range of 10-15%. This is a hypothesis, not a result.

## Market fit
Nasdaq stocks, daily bars, long only. Costs here are no commission (a placeholder) and 2 bps of slippage, so a +15%
target is not eaten by costs. The Nasdaq-100 list in the Strategy Tester is today's members. That is survivorship bias:
stocks that grew into the index are over-represented, and a long-only breakout rule gains from that. Read any result
with this in mind.

## Rules (signal on bar close, fill at next open)
- Wave 2: in the last 15 bars (this bar included), at least one close was 50% to 78.6% back down the last up-leg
  (`highest(in_fib_zone(0.5, 0.786, 5), 15) > 0`). The leg runs from the last confirmed 5-bar swing low to the swing high
  confirmed after it.
- Wave 3 trigger: `bos_up(5)`. This close is above the last confirmed 5-bar swing high, and the previous close was not.
- Trend: `sma(close,50) > sma(close,200)`.
- Score only (does not gate, `min_score: 0`): volume above average, `rvol(20) > 1.3`.
- Long only. No shorts.
- Exit: stop at 0.2 ATR(14) under the last confirmed 5-bar swing low (`close - swing_low(5) + 0.2 * atr(14)` is the
  distance from the close). Target +15%. Time stop 60 bars (60 sessions).
- A swing low is only confirmed 5 bars after it forms. If the wave-2 low is newer than that, the stop sits under an older
  low and is wider.
- Sizing: 1% of equity at risk per trade, position at most 20% of equity (`config/risk.yaml` limit). Costs: `market`.
- Tunable: pivot size n (5, used in three places), zone 0.5-0.786, target 15%, time stop 60.

## Evidence
- YAML header: no published test shows wave counts predict returns. The vault treats waves as a way to name structure,
  not as a signal.
- [[Elliott Wave]] note: no peer-reviewed evidence of predictive power was found, and Edgewise has not tested it. The
  count depends entirely on the zigzag size, and most published counts are revised as price moves. This strategy uses
  only confirmed swings, so it does not repaint. It does not check wave 3 length, wave 4 or wave 5. It tests only the
  wave-2 depth and the break.
- [[Fibonacci Retracement]] note, measured on BTCUSDT 4h (2019-01-01 to 2026-11-22), not on stocks: with a 5% zigzag,
  49.8% of legs were retracements (under 1) and 30.6% ended between 0.382 and 0.786. Pullbacks ending near 0.5 were 50
  against 43.5 for nearby ratios, and near 0.786 were 59 against 50.5. That is inside noise. The note's reading: fib zones
  mark the middle of where pullbacks usually end, not magnets. Any edge must come from confluence plus a trigger and must
  show in a backtest.
- Nothing is measured for this rule on Nasdaq stocks.

## Status
Not backtested yet. Run it in the Strategy Tester, NASDAQ stocks tab (Nasdaq-100, Swing). It is not "profitable" until it
passes `config/risk.yaml` `backtest_gates` and a forward test.

## Ideas to refine
Change one thing at a time.
- Target: 15% to 10%, the low end of Rassam's range. Check how many trades now hit the target before the 60-bar cap.
- Pivot size n: 5 to 3 or 8. It sets which leg counts as "wave 1" and how late the break is known. Move all three uses
  (`in_fib_zone`, `bos_up`, `swing_low`) together.
- Trend filter: swap `ma50 > ma200` for `close > ma200`, or drop it, to see how much it matters.
- Volume: set `min_score: 1` so `rvol(20) > 1.3` must hold.

## First grade, and v2 rejected (2026-11-29, [[2026-11-29 Crypto strategies round 3, managed exits]])
First Nasdaq-100 batch: F (347 out-of-sample trades, +0.086R, demo +6.8%). v2, break-even after 1R, was better in sample
(demo +73.4% against +67.9%) and worse out of sample: +0.076R, demo +1.5%, F.
