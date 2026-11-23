---
type: concept
status: draft
family: Classical
aliases: ['support-resistance flip', 'role reversal', 'S/R flip']
detector: edgewise.ta.zones:sr_flip_bull / sr_flip_bear
tags: [concept, classical]
source: claude
updated: 2026-11-23
---
# SR Flip

## Definition
A broken level changes role: old resistance becomes support after a breakout (and vice versa), and the first retest is the entry.

## Objective detection rule
A close crosses above a qualifying level (see [[Support and Resistance]]). Within `within` bars, the first bar whose low comes within tol × ATR of the level and closes above it fires `sr_flip_bull`. A close below level − tol×ATR cancels. Bearish mirrors it.

## Parameters
| Name | Default | Notes |
|---|---|---|
| n | 10 |  |
| tol | 0.15 |  |
| touches | 3 |  |
| within | 30 | bars allowed for the retest |

## Variants and where schools disagree
Some wait for a rejection candle on the retest; some accept a retest anywhere in the old range.

## Pitfalls
Fakeouts: a close back through the level cancels it. Several levels can break at once on one big candle. No lookahead: covered by `tests/test_strategy_engine.py::test_every_function_is_causal`.

## Data required
OHLC bars (any timeframe). Measured frequency: 2.9% of bars (bull) on BTC 1h 2025.


## Used by
- Not used by a strategy yet.
