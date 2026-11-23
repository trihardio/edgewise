---
type: concept
status: draft
family: Orderflow
aliases: []
detector: none
tags: [concept, orderflow]
source: claude
updated: 2026-11-24
---
# Absorption

## Definition
Heavy aggression that fails to move price: market orders keep hitting a level and passive limit orders soak them up. Large
negative [[Delta]] at a low that holds = sellers absorbed by passive buyers (bullish), and the mirror at a high. It shows the
passive side is in control at that level. It often comes before a reversal once the aggressors give up.

## Objective detection rule (draft, untested)
Bullish absorption at bar t:
1. `delta_t ≤ −k × median(|delta|, last 50 bars)` (heavy aggressive selling), and
2. `range_t ≤ m × ATR(14)` or `close_t ≥ low_t + 0.5 × range_t` (little progress), and
3. the bar's low is at or near a level (prior low, VAL, an [[Order Block]]).
Confirmed only when, within the next N bars, price closes above the bar's high. The signal is usable from the confirming bar
on, never at bar t.

## Parameters
| Name | Default | Notes |
|---|---|---|
| k | 3 | delta size vs its recent median |
| m | 0.5 | range vs ATR |
| N | 3 | bars to confirm |

## Variants and where schools disagree
Per-bar (above) vs per-row in a [[Footprint]] (one row with huge volume and the price stalling there). Some require an
[[Imbalance (Orderflow)]] against the absorbed side to fail.

## Pitfalls
- Absorption and initiative selling look identical until the next bars decide it. In the footprint example, the 189 BTC sell
  cell at $61,000 was *not* absorption: price kept falling.
- The confirmation needs future bars; a backtest that uses them at bar t has lookahead.
- One venue; iceberg orders.

## Data required
Bar-level delta (Binance klines are enough) or trades for the per-row version.

## Used by
- Not used by a strategy yet. Candidate confirmation for [[Liquidity Sweep]] setups.
