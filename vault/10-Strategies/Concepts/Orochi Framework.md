---
type: concept
status: stub
family: Other
aliases: ['Orochi', 'Orochi Trading']
detector: none
tags: [concept, framework, amt, orderflow]
source: claude
updated: 2026-11-24
---
# Orochi Framework

## What it is (public information only)
A paid trading-education community, "Orochi Trading", sold as memberships on Whop (seller handle `@orochitrading`), with
a YouTube channel `@OrochiTrading` and TikTok clips promoting it (e.g. account `44emirr`, NQ futures). Read 2026-11-24:
- **Components** (the two review pages and the promo clips agree): [[Auction Market Theory]],
  [[Volume Profile]] / [[Market Profile]] (TPO), [[VWAP]], orderflow ([[Delta]], [[Footprint]]), and in some versions
  [[Elliott Wave]]. One promo clip lists "AMT, VWAP, TPO, Rhythm and Orderflow to form narratives".
- **Stated purpose:** to answer three questions when you open a chart: *what bias should I have, where are my possible
  trade locations, and at what point does my bias change.* This is a review site's paraphrase of the listing
  (buttondown.com, 2026-11-15), not the seller's exact wording.
- **Markets:** crypto, metals, futures, forex; swing, intraday and scalping.
- **Not public:** concrete entry, stop and target rules; what "Rhythm" means; any performance record. Prices differ between
  review pages (about $65–$120 a month) and so do member counts. The reviews are affiliate-style. **Unverified.**

## Edgewise's reconstruction (not their method)
The three questions map onto notes that already exist. Each answer below is a rule Edgewise can compute and test:

| Question | Computable answer (draft) | Notes |
|---|---|---|
| Bias | Price vs yesterday's value area and VWAP; value migrating up or down over 3 sessions | [[Auction Market Theory]], [[VWAP]] |
| Location | Yesterday's VAH / VAL / POC, HVN / LVN edges, single prints, anchored VWAP ±1σ / ±2σ | [[Volume Profile]], [[Market Profile]] |
| Bias change | Acceptance on the other side of value (2 TPO periods), CVD divergence or absorption at the location | [[Cumulative Volume Delta]], [[Absorption]] |

"Rhythm" is unknown. It may mean time-of-day behaviour (opening drive, lunch, the close), which [[Kill Zones]] and session
logic already cover. That is a guess, marked as such.

> [!question] If you have the course material, paste the rules here (entries, stops, what "Rhythm" means). Edgewise can
> then write it as a strategy spec and backtest it. Until then this note is a map of public claims, not a strategy.

## Pitfalls
Narrative frameworks fit every chart after the fact. Only the computable rules above can be validated, against
`config/risk.yaml → backtest_gates`.

## Data required
OHLCV (30-minute or finer) for profiles and VWAP; trades or Binance taker volume for the orderflow layer.

## Sources
tradingmentorreviews.com/reviews/orochi-trading · buttondown.com/soniam84 (Orochi review, 2026-11-15) ·
whop.com/orochi-trading · youtube.com/@OrochiTrading (not readable by the fetcher) · TikTok @44emirr.
