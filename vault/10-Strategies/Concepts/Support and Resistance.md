---
type: concept
status: draft
family: Classical
aliases: ['S/R', 'SR']
detector: edgewise.ta.zones:support / resistance / near_support / near_resistance
tags: [concept, classical]
source: claude
updated: 2026-11-23
---
# Support and Resistance

## Definition
Price levels where price has turned more than once; support below price, resistance above.

## Objective detection rule
Every confirmed swing high and low (pivots of `n` bars each side, known n bars later) is merged into a level when within tol × ATR14 of it (the level moves to the average); otherwise it starts a new level. A level qualifies with ≥ `touches` pivots. `support` = nearest qualifying level at or below the close; `resistance` = nearest at or above. `near_support`: low ≤ support + tol×ATR and close ≥ support − tol×ATR.

## Parameters
| Name | Default | Notes |
|---|---|---|
| n | 10 | pivot size; bigger = major levels |
| tol | 0.15 | band half-width in ATRs |
| touches | 3 | pivots needed |

## Variants and where schools disagree
Horizontal levels (Edgewise) vs zones vs trendlines; wick vs close touches; round numbers and prior-day high/low (`pdh`, `pdl`) as levels.

## Pitfalls
Looser settings (n=5, 2 touches) put a level next to price on ~50% of BTC 1h bars, which makes it meaningless; the defaults give ~11%. No lookahead: covered by `tests/test_strategy_engine.py::test_every_function_is_causal`.

## Data required
OHLC bars (any timeframe). Measured frequency: near_support 10.6% of bars on BTC 1h 2025.


## Used by
- Not used by a strategy yet.
