---
type: concept
status: draft
family: ICT
aliases: ['0.75 fib', '75% retracement']
detector: edgewise.ta.zones:fib75
tags: [concept, ict]
source: claude
updated: 2026-11-23
---
# Fib 0.75 Area

## Definition
A deep retracement to about 75% of the last swing leg; inside ICT's optimal trade entry band (0.62–0.79), deeper in discount than the golden pocket.

## Objective detection rule
`fib75(n, dir, width)` = `fib_retrace` in 0.75 ± width (default 0.725–0.775) on the last confirmed swing leg (see [[Golden Zone (Fibonacci)]]).

## Parameters
| Name | Default | Notes |
|---|---|---|
| n | 5 |  |
| direction | up |  |
| width | 0.025 | half-width around 0.75 |

## Variants and where schools disagree
ICT's OTE uses 0.62/0.705/0.79; some traders use 0.75 as the single 'deep discount' line.

## Pitfalls
Same leg-selection lag as the golden zone. No lookahead: covered by `tests/test_strategy_engine.py::test_every_function_is_causal`.

## Data required
OHLC bars (any timeframe). Measured frequency: 1.2% of bars on BTC 1h 2025.


## Used by
- Not used by a strategy yet.
