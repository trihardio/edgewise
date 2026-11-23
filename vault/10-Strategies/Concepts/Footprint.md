---
type: concept
status: draft
family: Orderflow
aliases: ['Footprint Chart', 'Cluster Chart', 'Bid x Ask']
detector: none (figure code in scripts/concept_figures.py:footprint)
tags: [concept, orderflow]
source: claude
updated: 2026-11-24
---
# Footprint

## Definition
A candle opened up: for every price row inside the bar, the volume sold aggressively (at the bid) and bought
aggressively (at the ask). It shows *where inside the bar* each side was aggressive, which the candle hides. Common
displays: bid × ask numbers, delta per row, or total volume per row with the bar's POC.

## Objective detection rule
1. Take every trade with its aggressor side ([[Delta]]).
2. Cell key = (bar = floor(time, timeframe), row = floor(price / row size) × row size).
3. Cell = (sell qty, buy qty); cell delta = buy − sell; bar delta = Σ cell deltas; bar POC = row with the most volume.
4. Diagonal imbalances and stacked imbalances: see [[Imbalance (Orderflow)]].

## Parameters
| Name | Default | Notes |
|---|---|---|
| timeframe | 1m–5m | footprints get unreadable on high timeframes |
| row size | tick × k | the figure uses $50 on BTC; change it and the picture changes |
| imbalance ratio | 3:1 | diagonal, see [[Imbalance (Orderflow)]] |

## Variants and where schools disagree
Bid × ask vs delta vs volume footprints show the same data three ways. Some platforms compare bid and ask on the same row
(horizontal) instead of diagonally. Educators read "finished" vs "unfinished" auctions at the bar extremes (zero volume on
one side at the high or low), see [[Exhaustion]].

## Pitfalls
- Needs trade-level data. Binance aggTrades merge the fills of one taker order at one price, so counts are
  "aggregated trades", not fills.
- One venue. The same coin trades on many books at once.
- A footprint is only complete when the bar closes. Reading a live bar's cells is fine, but backtests must use closed bars.

## Measured (2026-11-24): a real footprint
BINANCE:BTCUSDT spot, 2026-11-20 15:05–15:17 UTC, the 12 minutes with the largest move that stayed under 120k trades.
38,358 aggregated trades, 1,034.2 BTC, net delta **−367.7 BTC**, price **−$993**. 18 diagonal imbalance cells, one
stack of 3+.

![[assets/concepts/footprint-btc-1m.png]]

How to read it: at 15:13 the $61,000 row printed **189.1 BTC sold vs 27.2 bought**, the largest cell in the window. The
next bars kept falling, so this was *initiative* selling that worked. Had price held 61,000 and turned up, the same cell
would have been [[Absorption]].

## Data required
Trades with aggressor side: crypto free; US paid; IDX not available free.

## Used by
- Not used by a strategy yet.

Related: [[Delta Flow Profile]] · [[Volume Profile]] · [[Orderflow]]
