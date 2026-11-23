---
type: concept
status: draft
family: ICT
aliases: ['Change in State of Delivery']
detector: edgewise.ta.zones:cisd_bull / cisd_bear
tags: [concept, ict]
source: claude
updated: 2026-11-23
---
# CISD

## Definition
ICT: delivery flips from selling to buying (or back) when a candle body closes through the opening price of the run of candles that delivered price into the extreme. Fires earlier than a break of structure, with less confirmation.

## Objective detection rule
Track the most recent unbroken run of down-close candles (≥ `min_run`). Level = the OPEN of the first candle in that run. The first later candle that is not down-close and CLOSES above the level fires `cisd_bull`; a newer down run replaces the level. Bearish mirrors it with up-close runs.

## Parameters
| Name | Default | Notes |
|---|---|---|
| min_run | 1 | shortest run that counts; 2+ cuts noise |

## Variants and where schools disagree
Third-party definitions differ: the first candle's open of the run (LuxAlgo, used here) vs the nearest candle's open; TradingFinder uses the 1–4 candles before. No original ICT text was found. Body close, never a wick.

## Pitfalls
Fires often on its own (~13% of bars); pair it with a sweep or a location (POI, discount). No lookahead: covered by `tests/test_strategy_engine.py::test_every_function_is_causal`.

## Data required
OHLC bars (any timeframe). Measured frequency: 12.9% of bars (bull) on BTC 1h 2025.
Sources: [LuxAlgo: Change in State of Delivery](https://www.luxalgo.com/library/concept/change-in-state-of-delivery/); [TradingFinder CISD script](https://www.tradingview.com/script/g5X05qNk-Change-in-State-of-Delivery-CISD-ICT-TradingFinder-Liquidity-1)

## Used by
- Not used by a strategy yet.
