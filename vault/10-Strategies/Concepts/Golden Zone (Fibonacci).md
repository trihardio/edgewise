---
type: concept
status: draft
family: Classical
aliases: ['golden pocket', 'golden zone']
detector: edgewise.ta.zones:golden_zone / in_fib_zone / fib_retrace
tags: [concept, classical]
source: claude
updated: 2026-11-23
---
# Golden Zone (Fibonacci)

## Definition
The 0.618–0.65 retracement of the last swing leg (the golden pocket), where trend pullbacks often turn.

## Objective detection rule
`fib_retrace(n, dir)`: for an up-leg (last confirmed swing low, then a swing high confirmed after it), retrace = (swing high − close) / (swing high − swing low). `golden_zone` = retrace in 0.618..0.65. For the 0.5–0.618 reading use `in_fib_zone(0.5, 0.618)`.

## Parameters
| Name | Default | Notes |
|---|---|---|
| n | 5 | pivot size of the swing leg |
| direction | up | 'down' for short setups |

## Variants and where schools disagree
Golden pocket = 0.618–0.65 (some extend to 0.66/0.666); 'golden zone' is sometimes said for 0.5–0.618. 0.5 is not a Fibonacci ratio but a common level.

## Pitfalls
Which leg you measure decides everything; Edgewise uses the last two confirmed pivots in order, so it is mechanical but lags by n bars. NaN when the pivots are in the wrong order. No lookahead: covered by `tests/test_strategy_engine.py::test_every_function_is_causal`.

## Data required
OHLC bars (any timeframe). Measured frequency: 0.9% of bars (up-leg) on BTC 1h 2025.
Sources: [LuxAlgo: Golden Pocket](https://www.luxalgo.com/library/concept/golden-pocket/); [CoinGecko](https://www.coingecko.com/learn/what-is-golden-pocket-golden-ratio-trading)

## Used by
- Not used by a strategy yet.
