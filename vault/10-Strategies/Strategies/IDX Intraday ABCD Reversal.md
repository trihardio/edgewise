---
type: strategy
status: spec
market: idx
symbols: [IDX:BBRI, IDX:BBCA, IDX:TLKM, IDX:ASII, IDX:ADRO]
timeframe: 1h
yaml: strategies/idx-intraday-abcd-reversal.yaml
tags: [strategy, intraday, idx, harmonic, abcd]
source: claude
updated: 2026-11-25
---
# IDX Intraday ABCD Reversal

Built 2026-11-25 for Rassam to refine (he asked for strategies from Elliott waves, AB=CD and the other learned concepts, with targets of at least 3-5% a trade intraday and 10-15% swing). Concepts: [[Harmonic Patterns]], [[Fibonacci Retracement]], [[VWAP]].
Strategy Tester: grouped under IDX stocks, intraday mode. Long only, hourly bars, target +5%.

## Hypothesis
On hourly bars, an A-B-C correction that reaches the AB=CD zone should end and turn up. Wait until after the first hour of
the day. The vault measured the day's high in the first hour on 64% of IDX stock-days, so buying early buys near the
top on average. Trade only stocks that move at least 1% an hour, because a 4% target needs movement.

## Market fit
IDX stocks on the hourly chart. Yahoo keeps about 2 years of hourly bars, so the test starts 2025-01-01. Long only
because IDX retail cannot short. A 4% target against a 1.3% round trip leaves about 2.7%, under Rassam's 3% floor, so the
cost is the main risk here. The tester's intraday mode caps the hold at 3 trading days (21 hourly bars).

## Rules (signal on bar close, fill at next open)
- After the first hour: `hour('Asia/Jakarta') >= 10`. The 09:00 bar never signals.
- Zone: `abcd('bull', 3)`. The bar trades into the AB=CD zone of the last three confirmed 3-bar swings. C has retraced
  0.382 to 0.886 of AB, and D sits at 1.0 to 1.272 times AB beyond C.
- Turn up: `close > open`.
- Movement: `atr(14) / close * 100 >= 1.0` (hourly ATR at least 1% of price).
- Score only (does not gate, `min_score: 0`): close above the day's VWAP, `close > avwap('D')`.
- Stop: -2.5%. Target: +5%. Time stop: 21 hourly bars. Long only.
- Risk: 1% of equity per trade, position capped at 20% (`config/risk.yaml`).
- Costs: market (fees, slippage, IDX lot of 100 shares).
- Swings are confirmed pivots, so no lookahead. A 3-bar swing is known 3 bars after it forms.

## Evidence
- Day's high in the first hour on 64% of IDX stock-days, the low on 54%. Buying the open buys the top of the day on
  average. From [[2026-11-24 IDX Brief day-by-day]] (hourly bars, in-sample).
- AB=CD has no independent test the vault could find ([[Harmonic Patterns]]). The D-042 measure covered the nine XABCD
  patterns on daily bars, found a gap that was gone after 2025-05-31, and ended with "not a signal".
- [[Fibonacci Retracement]] on BTC 4h: pullbacks do not stop at Fibonacci levels more often than at nearby ratios.
- No test of AB=CD on IDX hourly bars exists in the vault. The timing filter (after the first hour) and the 1% ATR floor
  are reasoned from the first-hour fact, not measured.

## Status
Not backtested yet. Run it in the Strategy Tester: IDX stocks tab, All IDX, Intraday.

## Ideas to refine
Change one thing at a time.
- Target: set to +5% on 2026-11-25 (a 4% target nets under Rassam's 3% minimum after IDX's ~1.3% costs); try +6% next.
- Pivot size `n` in `abcd` (3 now). Try 4 or 5 for bigger legs.
- ATR floor: 1.0% now. Try 0.8% or 1.5%.
- VWAP score: make `close > avwap('D')` a gate instead of a score.
