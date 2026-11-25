---
type: strategy
status: spec
market: us
symbols: [NASDAQ:AAPL, NASDAQ:MSFT, NASDAQ:NVDA, NASDAQ:AMZN, NASDAQ:GOOGL]
timeframe: 1h
yaml: strategies/nasdaq-intraday-abcd-reversal.yaml
tags: [strategy, harmonic, abcd, fibonacci, nasdaq, intraday]
source: claude
updated: 2026-11-25
---
# NASDAQ Intraday ABCD Reversal

Built 2026-11-25 for Rassam to refine (he asked for strategies from Elliott waves, AB=CD and the other learned concepts, with targets of at least 3-5% a trade intraday and 10-15% swing). Concepts: [[Harmonic Patterns]] (AB=CD), [[Fibonacci Retracement]].
An IDX version exists: `strategies/idx-intraday-abcd-reversal.yaml`.

## Hypothesis
After a move down (A to B), a bounce (B to C) and a second move down (C to D) of about the same size as the first, price
often turns. This is the AB=CD pattern. Buying the completion after the opening hour, when the opening auction's noise has
passed, catches the bounce. The target is +3%, the low end of Rassam's intraday range of 3-5%. This is a hypothesis, not a
result.

## Market fit
Nasdaq stocks, hourly bars, long only. Costs here are no commission (a placeholder) and 2 bps of slippage. The YAML
notes that Yahoo keeps about 2 years of hourly bars, so it starts at 2025-01-01. That is one market regime and few
trades. The Nasdaq-100 list is today's members (survivorship bias).

## Rules (signal on bar close, fill at next open)
- Time: `hour('America/New_York') >= 10`. The bar's New York hour is 10 or later, so the opening hour is skipped.
- Zone: `abcd('bull', 3)`. The bar trades into the AB=CD zone projected from the last confirmed 3-bar swings, and closes
  at or above the bottom of the zone. C has retraced 0.382 to 0.886 of AB. D sits at 1.0 to 1.272 times AB beyond C.
- Reaction: `close > open` (an up bar).
- Trend: `close > ema(close,70)`. 70 hourly bars is about 10 sessions at the 7 bars a day the 21-bar time stop implies.
- Score only (does not gate, `min_score: 0`): volume above average, `rvol(20) > 1.3`.
- Long only. No shorts.
- Exit: stop -1.5%, target +3%, time stop 21 hourly bars (3 days).
- Sizing: 1% of equity at risk per trade, position at most 20% of equity (`config/risk.yaml` limit). Costs: `market`.
- Tunable: swing size n (3), target 3%, stop 1.5%, EMA length 70, first allowed hour (10).

## Evidence
- YAML header: AB=CD has no independent test the vault could find.
- [[Harmonic Patterns]] note: AB=CD is one of its eleven shapes (BC 0.382-0.886 of AB, CD equal to AB, with CD at 1.13-2.618
  of BC in Carney's text). Its measured tests cover the nine XABCD patterns on IDX daily and BTC, not AB=CD, and not
  hourly stocks. The same note says a zone matters only once price reacts, and that a zone fails when price pushes
  through on strong volume with no rejection. It also notes that an AB=CD is the same picture as an [[Elliott Wave]] zigzag
  whose wave C equals wave A.
- [[Fibonacci Retracement]] note, measured on BTCUSDT 4h: pullbacks did not stop at Fibonacci levels more often than at
  nearby ratios.
- Not measured: this rule, hourly Nasdaq stocks, how often a +3% move happens inside 21 hourly bars.

## Status
Not backtested yet. Run it in the Strategy Tester, NASDAQ stocks tab (Nasdaq-100, Intraday). It is not "profitable" until it
passes `config/risk.yaml` `backtest_gates` and a forward test.

## Ideas to refine
Change one thing at a time.
- Target: 3% to 4%, toward the middle of Rassam's 3-5% range. Compare how many trades end on the target and how many on the
  21-bar time stop.
- Swing size n: 3 to 5 gives fewer and larger AB=CD legs.
- Trend filter: EMA 70 to a longer EMA, or none, to see what it removes.
- Volume: set `min_score: 1` so `rvol(20) > 1.3` must hold.
