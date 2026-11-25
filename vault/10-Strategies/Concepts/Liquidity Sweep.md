---
type: concept
status: draft
family: ICT
aliases: ['Liquidity Grab', 'Stop Run', 'Judas Swing', 'Sweep and Reclaim']
detector: edgewise.ta.structure:sweep_low / sweep_high (DSL sweep_low(n), sweep_high(n)); equal_lows / equal_highs
tags: [concept, ict, smc]
source: claude
updated: 2026-11-24
---
# Liquidity Sweep

## Definition
Price trades through a level where stops rest (a swing extreme, equal highs/lows, prior day high/low), then closes back
on the original side. The wick takes the resting orders; the close shows the break was not accepted. Read as a
failed break, so the trade is the fade back into the range.

## Objective detection rule
Using the project's causal swing (`swing_low(n)`: pivot with n bars each side, known n bars after it forms):
- Sell-side sweep (long setup), bar t: `low[t] < SL[t-1]` and `close[t] > SL[t-1]`, SL = last confirmed swing low. DSL `sweep_low(n)`.
- Buy-side sweep (short setup): `high[t] > SH[t-1]` and `close[t] < SH[t-1]`. DSL `sweep_high(n)`.
- Level variants with no DSL function yet, written as expressions: prior day low `low < pdl() and close > pdl()`;
  equal lows `equal_lows(n,tol)` then the same wick-and-close test.
- Entry at the next bar's open (the engine fills there). "Within k bars": `highest(sweep_low(3), k) > 0`.

## Parameters
| Name | Default | Notes |
|---|---|---|
| n (swing bars each side) | 3 | larger n = fewer, more significant levels |
| k (bars the signal stays valid) | 8 | project strategies used 8 |
| min wick depth | 0 (not coded) | candidate: wick beyond level >= 0.1 x ATR(14), to skip tick-through noise |

## Variants and where schools disagree
ICT: sweep of a session or daily high/low, expecting a reversal to the opposite side of the range. SMC: inducement then
sweep of an internal swing. Some require the reclaim within 1 bar (this definition), others allow 2-3 bars.

## Pitfalls
- A swing is only known n bars later; using the pivot bar itself is lookahead. The DSL shifts it, so use the DSL.
- In a strong trend a sweep is a continuation pause, not a reversal: filter by regime (ADX, HTF trend).
- Fees: BTC round trip is about 0.24% at spot taker fees plus 2 bps slippage (`config/markets.yaml`), so a target
  nearer than about 1 x ATR on 15m loses most of its edge to costs.

## Measured
Not measured in isolation. As a rule inside strategies on BINANCE:BTCUSDT, every sweep strategy so far graded D or F
(see [[Strategy Grades]]); best sweep result: ICT Silver Bullet v2 (tuned) 15m, out-of-sample 54.8% win on 31 trades,
expectancy +0.05R, full-sample expectancy -0.12R.

## Data required
OHLC bars, any timeframe.

## Used by
- [[ICT Sweep CISD POI]], [[ICT Silver Bullet]]
