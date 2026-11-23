---
type: concept
status: draft
family: Classical
aliases: ['AOI']
detector: edgewise.ta.zones:aoi_bull / aoi_bear
tags: [concept, classical]
source: claude
updated: 2026-11-23
---
# Area of Interest

## Definition
A broad area where price has reacted many times; the place to watch, inside which a precise POI is the entry. Edgewise convention, since sources often treat AOI and POI as the same.

## Objective detection rule
`aoi_bull` = `near_support(n=20, tol=0.5, touches=4)`: a support level built from bigger swings, ≥ 4 touches, a ±0.5 ATR band. `aoi_bear` uses resistance.

## Parameters
| Name | Default | Notes |
|---|---|---|
| n | 20 | bigger swings = higher-timeframe feel |
| tol | 0.5 | wider band |
| touches | 4 |  |

## Variants and where schools disagree
Many use the higher timeframe (4h/daily) for AOIs and the lower one for POIs. Edgewise is single-timeframe today; bigger `n` approximates it.

## Pitfalls
Defined on one timeframe; a true multi-timeframe AOI needs resampled data (not in the DSL yet). No lookahead: covered by `tests/test_strategy_engine.py::test_every_function_is_causal`.

## Data required
OHLC bars (any timeframe). Measured frequency: ~10% of bars on BTC 1h 2025.


## Used by
- Not used by a strategy yet.
