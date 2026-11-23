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
# Exhaustion

## Definition
Aggression fading at an extreme: each new push to a high (or low) prints less volume and smaller [[Delta]] than the last,
and the extreme row of the [[Footprint]] is thin. The trend is running out of new aggressive participants. In
[[Auction Market Theory]] terms the auction found no more buyers, so it should turn ("excess").

## Objective detection rule (draft, untested)
Bearish exhaustion at a confirmed swing high H_k (fractal n):
1. `H_k > H_(k−1)` (a new high), and
2. volume over the push into H_k < volume into H_(k−1), and delta into H_k < delta into H_(k−1), and optionally
3. in the footprint, the top row's volume ≤ the 10th percentile of cell volume in that bar.
Bullish mirrors it.

## Parameters
| Name | Default | Notes |
|---|---|---|
| n | 3 | swing confirmation |
| push | bars since the last swing low | window for "volume into the high" |
| thin row | 10th percentile | footprint version only |

## Variants and where schools disagree
Footprint educators call a high with zero volume on one side "finished" (the auction completed) and one with volume on
both sides "unfinished", which they expect to be revisited (unverified: an educator convention, not a tested rule). This
overlaps with [[Cumulative Volume Delta]] divergence.

## Pitfalls
The swing is confirmed n bars late. "Less volume" in crypto can just be the time of day (Asia vs US hours); compare like
with like, or normalise by time-of-day volume.

## Data required
Bar-level delta (Binance klines) or trades for the footprint version.

## Used by
- Not used by a strategy yet.
