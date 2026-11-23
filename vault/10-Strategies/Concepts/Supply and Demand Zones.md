---
type: concept
status: draft
family: Classical
aliases: ['S/D', 'demand zone', 'supply zone', 'RBR', 'DBR', 'RBD', 'DBD']
detector: edgewise.ta.zones:in_demand / in_supply
tags: [concept, classical]
source: claude
updated: 2026-11-23
---
# Supply and Demand Zones

## Definition
A small consolidation (the base) that price left with an impulsive move: demand below price (left by a rally), supply above (left by a drop). Fresh zones (never revisited) are preferred.

## Objective detection rule
An impulse candle has body ≥ k × ATR14 and closes beyond the base. The base = 1..`base` consecutive small candles right before it (body ≤ 0.5 × ATR14). Demand zone = base high (proximal) .. base low (distal), known at the impulse bar. `in_demand` is true when a later bar's low reaches the proximal edge; with `fresh=1` only the first touch counts. A close below the distal edge deletes the zone. Up to 5 zones tracked. Supply mirrors it.

## Parameters
| Name | Default | Notes |
|---|---|---|
| k | 1.5 | impulse body in ATRs |
| base | 3 | max base candles |
| max_age | 100 | bars a zone lives |
| fresh | 1 | 1 = first touch only |

## Variants and where schools disagree
Pattern names: rally-base-rally / drop-base-rally (demand), rally-base-drop / drop-base-drop (supply). Base rules differ: one candle that breaks the trend vs any small-bodied candles. Zone edges: wicks vs bodies.

## Pitfalls
A zone is only known when the impulse closes. 'Fresh' depends on how far back you look. Thresholds in ATRs make it work across assets. No lookahead: covered by `tests/test_strategy_engine.py::test_every_function_is_causal`.

## Data required
OHLC bars (any timeframe). Measured frequency: 0.6% of bars (demand) on BTC 1h 2025.
Sources: [LuxAlgo: supply & demand zones](https://www.luxalgo.com/library/concept/supply-and-demand-zones.md); [QuantInsti](https://www.quantinsti.com/articles/supply-demand-trading/)

## Used by
- Not used by a strategy yet.
