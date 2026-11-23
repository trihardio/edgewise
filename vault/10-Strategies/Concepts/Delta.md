---
type: concept
status: draft
family: Orderflow
aliases: ['Volume Delta', 'Bar Delta']
detector: edgewise.ta.library:bar_delta (OHLCV estimate only)
tags: [concept, orderflow]
source: claude
updated: 2026-11-24
---
# Delta

## Definition
Every trade has a buyer and a seller. **Delta** counts who crossed the spread: volume bought by aggressive buyers
(market orders lifting the offer) minus volume sold by aggressive sellers (market orders hitting the bid), per bar or per
price row. Positive delta = buyers were the aggressors; it says nothing about who was *right*. The passive side (limit
orders) can absorb all of it, see [[Absorption]].

## Objective detection rule
- **Real (trades):** `delta = Σ qty where the aggressor bought − Σ qty where the aggressor sold`. In Binance aggTrades the
  flag `m = true` means the buyer was the maker, so the aggressor **sold**.
- **Real (bars, Binance only):** Binance klines carry `taker_buy_base_asset_volume` (field 9), so
  `delta = 2 × taker_buy − volume` for every bar, free, no tick data needed. Bybit klines do not have this field. ccxt's
  `fetch_ohlcv` drops it, so Edgewise's loader does not see it yet (idea filed in [[Ideas]]).
- **Estimate (OHLCV):** `bar_delta()` = `volume × (2·close − high − low) / (high − low)`, i.e. close location in the bar.

## Parameters
| Name | Default | Notes |
|---|---|---|
| timeframe | chart TF | delta is summed per bar |
| row | tick × k | only for per-price delta ([[Footprint]], [[Delta Flow Profile]]) |

## Variants and where schools disagree
- **No aggressor flag (US, IDX):** classify trades with the Lee–Ready rule (trade above the quote midpoint = buy; at the
  midpoint use the tick test), Lee & Ready, *Journal of Finance* 1991. Or **bulk volume classification**: buy share of a
  bar = Φ(ΔP / σ_ΔP) (Easley, López de Prado & O'Hara, 2012). Both are estimates.
- **Spot vs perp delta:** perp volume on crypto is usually larger than spot; the two can disagree. Name the venue.

## Pitfalls
- One venue is not the market. Binance spot BTC is one book of many.
- Iceberg and passive orders are invisible to delta: large passive buying shows as *negative* delta.
- The estimate gets the sign wrong about one bar in three (measured below). Never call it "delta" in a report without "est.".

## Measured (2026-11-24, `scripts/concept_figures.py`)
`bar_delta()` against real taker delta on BINANCE:BTCUSDT:

| Sample | Bars | Pearson r | Same sign |
|---|---|---|---|
| 1m, 2026-11-20 (UTC day) | 1,440 | 0.629 | 64.1% |
| 1h, 2024-01-01 → 2026-11-22 | 25,368 | 0.425 | 65.3% |

![[assets/concepts/delta-real-vs-estimate.png]]

## Data required
Crypto: free (Binance klines or aggTrades). US: paid trade + quote data. IDX: no free trade-level source found.

## Used by
- Not used by a strategy yet. Confluence item 5 in the trade planner (orderflow confirmation) is where it belongs.

Related: [[Cumulative Volume Delta]] · [[Footprint]] · [[Orderflow]]
