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

## In the app (2026-11-27)
The Chart's MACD pane follows TradingView's built-in: EMA 12 and 26 (each seeded with a simple average), signal EMA 9 of the MACD (first value on bar 33), histogram in four colours (above or below zero, rising or falling). Checked on TradingView itself (2026-11-27, Pine built-in STD;MACD): MACD #2962ff, signal #ff6d00, histogram #26a69a / #b2dfdb / #ffcdd2 / #ff5252, zero line grey at 50% — the app matches. TradingView's legacy MACD (its scripting API's `MACD`) uses #0094ff / #ff6a00 instead. Lengths and MA types are in its settings (double-click "MACD" in the legend). D-089, D-090.
