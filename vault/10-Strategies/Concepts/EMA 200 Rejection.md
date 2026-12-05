---
type: concept
status: draft
family: Indicators
aliases: ['EMA 200 reversal', '200 EMA rejection']
detector: edgewise.strategies.expr (ema, highest, prev); no dedicated detector
tags: [concept, indicators]
source: claude
updated: 2026-11-29
---
# EMA 200 Rejection

## Definition
Price that was trading below the 200-bar exponential average rallies up into it, trades through or touches it, and closes back below. The average acts as dynamic resistance (bearish side; mirror for a bullish bounce from above).

## Objective detection rule
With `E = ema(close, 200)` (bars closed at decision time, no lookahead):
- Rally from below: `highest(close < E, 30) > 0 and prev(close, 12) < prev(E, 12)` (price was below the average recently and 12 bars ago).
- Touch: `high >= E * (1 - tol)` on some bar within the last `k` bars; `tol` about 0.005 (0.5%), or use `0.25 * atr(14)` as a distance.
- Rejection: that bar (or a later one) closes below `E`: `highest(high >= E and close < E, k) > 0`.
Write it as one rule, then add a trigger (for example `cisd_bear`) so the entry is a close, not a touch.

## Parameters
| Name | Default | Notes |
|---|---|---|
| length | 200 | 4h bars = about 33 days; needs 200 bars of warm-up |
| k | 3 | bars allowed between the touch and the trigger |
| tol | 0.5% | or an ATR fraction; untuned |

## Variants and where schools disagree
SMA vs EMA 200; daily 200 read on 4h bars (needs a higher-timeframe reader, not in the DSL). Retail treats the 200 as the line in the sand ([[Indicators]]); no school gives an objective touch rule.

## Pitfalls
EMA is a trend proxy: do not stack it with another trend average (same information). A close above the average for several bars is a regime change, not a rejection. Unmeasured on crypto. Only measured on IHSG: the 200-session average held 44.1% of touches vs 38.3% for a random level at the same distance ([[Market Theories]]); the "only above the 200-bar average" filter showed no edge there.

## Data required
OHLC bars (any timeframe), 200+ bars of history.

## Used by
- Not used by a strategy yet.
