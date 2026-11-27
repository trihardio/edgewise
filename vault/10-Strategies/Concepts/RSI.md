---
type: concept
status: draft
family: Indicators
aliases: ['Relative Strength Index']
detector: 'edgewise.ta.indicators:rsi (DSL: rsi)'
tags: [concept, indicators]
source: claude
updated: 2026-11-23
---
# RSI

## Definition
Wilder's 0–100 momentum oscillator; above 70 overbought, below 30 oversold by convention.

## Objective detection rule
`rsi(close, 14)`. Examples: `rsi(close,14) < 30`, `crosses_above(rsi(close,14), 50)`.

## Parameters
| Name | Default | Notes |
|---|---|---|
| n | 14 |  |

## Variants and where schools disagree
50-line trend filter vs 30/70 reversal; divergence (not in the DSL yet).

## Pitfalls
In trends RSI stays overbought/oversold for long stretches. No lookahead: covered by `tests/test_strategy_engine.py::test_every_function_is_causal`.

## Data required
OHLC bars (any timeframe). Measured frequency: n/a (continuous).


## Used by
- Not used by a strategy yet.

## In the app (2026-11-27)
The Chart's RSI pane follows TradingView's built-in: Wilder's RMA over 14 closes (first value on bar 14; RSI 100 when there are no down moves), dashed 70/50/30 bands and the band fill. Checked on TradingView itself (2026-11-27, the Pine built-in STD;RSI its Indicators dialog adds): the yellow RSI-based MA (SMA 14, #fdd835) is on by default and the 70/30 gradient fills are drawn, so the app now shows both. Every input is in its settings (double-click "RSI" in the chart legend). D-089, D-090.
