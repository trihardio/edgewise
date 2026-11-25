---
type: concept
status: draft
family: Indicators
aliases: ['Moving Average Convergence Divergence']
detector: 'edgewise.ta.library:macd (DSL: macd, macd_signal, macd_hist)'
tags: [concept, indicators]
source: claude
updated: 2026-11-23
---
# MACD

## Definition
EMA(12) − EMA(26) of price, its EMA(9) signal line, and their difference (histogram); a trend and momentum gauge.

## Objective detection rule
`macd(close,12,26,9)`, `macd_signal(close)`, `macd_hist(close)`. Cross: `crosses_above(macd(close), macd_signal(close))`; momentum turning: `rising(macd_hist(close), 1)`.

## Parameters
| Name | Default | Notes |
|---|---|---|
| fast | 12 |  |
| slow | 26 |  |
| signal | 9 |  |

## Variants and where schools disagree
Histogram vs line crosses; zero-line filter; divergence (not in the DSL yet).

## Pitfalls
Lagging by construction; whipsaws in ranges. No lookahead: covered by `tests/test_strategy_engine.py::test_every_function_is_causal`.

## Data required
OHLC bars (any timeframe). Measured frequency: n/a (continuous).


## Used by
- Not used by a strategy yet.
