---
type: concept
status: draft
family: SMC
aliases: ['POI']
detector: edgewise.ta.zones:poi_bull / poi_bear
tags: [concept, smc]
source: claude
updated: 2026-11-23
---
# Point of Interest

## Definition
A zone where smart money is expected to fill orders: in Edgewise, an order block, a fair value gap, or a fresh supply/demand zone. Many traders use POI and AOI interchangeably.

## Objective detection rule
`poi_bull` = `in_ob_bull(n)` or `in_fvg_bull(20)` or `in_demand()`. With `sweep > 0` it also needs a sell-side sweep (`sweep_low(n)`) within the last `sweep` bars, the stricter school's rule. Bearish mirrors it.

## Parameters
| Name | Default | Notes |
|---|---|---|
| n | 3 | swing size for OB/sweep |
| sweep | 0 | 0 = no sweep needed |

## Variants and where schools disagree
Not every OB is a POI: stricter traders demand a liquidity sweep, an FVG and a discount location. Combine with `discount()` or `golden_zone()` for that.

## Pitfalls
A union of three detectors fires often (~32% of BTC 1h bars). Use it as a location filter, never as an entry on its own. No lookahead: covered by `tests/test_strategy_engine.py::test_every_function_is_causal`.

## Data required
OHLC bars (any timeframe). Measured frequency: 31.8% of bars (bull, no sweep) on BTC 1h 2025.
Sources: [Altrady: POIs and Fibonacci](https://www.altrady.com/crypto-trading/smart-money-concept/points-of-interest-poi-fibonacci-smart-money-trading)

## Used by
- Not used by a strategy yet.
