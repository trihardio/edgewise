---
type: concept
status: draft
family: Classical
aliases: ['breakout retest', 'untested breakout level']
detector: edgewise.ta.zones:breakout_retest_bull / breakout_retest_bear
tags: [concept, classical]
source: claude
updated: 2026-11-23
---
# Untested Area After Breakout

## Definition
After price breaks a level, the area just beyond it is untested until price comes back to it; the first return is a classic continuation entry.

## Objective detection rule
On a bullish BOS (close breaks the last confirmed swing high), remember the level. Price must first leave the area (a low above level + tol × ATR). The first later bar whose low comes back within tol × ATR of the level and closes at or above it fires. A close below the level or `within` bars passing cancels. Bearish mirrors it.

## Parameters
| Name | Default | Notes |
|---|---|---|
| n | 3 | swing size |
| tol | 0.25 | band in ATRs |
| within | 50 | bars allowed |

## Variants and where schools disagree
Same idea as [[SR Flip]] but on a single swing point instead of a multi-touch level.

## Pitfalls
Without the 'price must leave first' rule, the bar after the breakout would always count as a retest. No lookahead: covered by `tests/test_strategy_engine.py::test_every_function_is_causal`.

## Data required
OHLC bars (any timeframe). Measured frequency: 1.2% of bars (bull) on BTC 1h 2025.


## Used by
- Not used by a strategy yet.
