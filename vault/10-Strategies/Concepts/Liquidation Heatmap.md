---
type: concept
status: draft
family: Orderflow
aliases: ['Liquidation heatmap', 'Liquidation map', 'Liquidation levels', 'Liq clusters', 'Stop hunt', 'Liquidation sweep', 'Liquidation cascade']
detector: edgewise.data.liquidations (Chart → Liquidations panel; tool data.liquidations)
tags: [concept, crypto, derivatives, liquidity]
source: claude
updated: 2026-11-25
---
# Liquidation Heatmap

## Definition
A map of prices where leveraged perpetual-futures positions would be force-closed. Longs opened at p with leverage L
are liquidated near p·(1 − 1/L + MM), shorts near p·(1 + 1/L − MM) (MM = maintenance margin). A forced close is a
market order in the direction of the move, so a band of liquidations can feed a cascade (Elliptic: cascades form
when many traders share similar leverage and their thresholds sit in a narrow band).

**Every heatmap is a model.** Exchanges do not publish where open positions sit. Coinglass and Hyblock models are
proprietary. Public scripts reconstruct the map from rises in open interest × assumed leverage tiers (10x/25x/50x/100x
are common), and one states the entry × (1 ∓ 0.95/L) rule. Glassnode's Hyperliquid map is the exception: it reads
the actual on-chain positions of the largest Hyperliquid accounts (one venue only).

## Edgewise model (`src/edgewise/data/liquidations.py`)
1. Each 5-minute rise in open interest opens that many contracts, each with one long and one short side, at the
   bar's (H+L+C)/3.
2. The size is split 30/30/25/15% over 10/25/50/100x (assumed), MM = 0.5%.
3. Falling open interest shrinks every level in proportion (which positions closed is unknown).
4. A level disappears once price trades through it (longs at the low, shorts at the high).
Causal: the map used at bar t holds bars before t only. Data: Bybit public v5 API (5-minute OI kept ≥ 120 days back;
Binance keeps only 30 days). Tested in `tests/test_liquidations.py`.

Free data checked 2026-11-25: Binance `futures/data/openInterestHist` (30 days of 5-min), Bybit `v5/market/open-interest`
(≥ 120 days), OKX `public/liquidation-orders` (actual filled liquidations, but only ~21 hours of BTC in 3,000 rows).
Paid: Coinglass, Amberdata, CoinAPI, CoinMetrics history.

## Measured: 180 days of Bybit 5-minute bars, 2026-05-29 → 2026-11-25 (BTC, ETH, SOL perpetuals)
Cluster = nearest 0.3% window between 0.3% and 5% from price holding ≥ X% of open interest. Events at most one per
side per hour. "Reversal" return = 4-hour move away from the cluster. Baseline: 4h up 50–51%, mean ≈ 0. Cost 0.11%
round trip (taker 0.055% × 2).

**"Stop hunt" (wick through the cluster, close back):** no edge.

| Long-liq cluster swept and reclaimed | X = 0.5% | 1% | 2% |
|---|---|---|---|
| BTC 4h mean / win | +0.04% / 54% (n=94) | +0.05% / 61% (62) | +0.44% / 75% (24), t 2.6 |
| ETH | +0.06% / 52% (162) | −0.12% / 47% (91) | −0.03% / 45% (31) |
| SOL | +0.09% / 52% (157) | +0.16% / 58% (78) | −0.06% / 52% (25) |

The one strong cell (BTC 2%) failed on ETH and SOL: noise. The short side (squeeze swept and rejected) was mixed too.

**"Flush" (price closes *through* a long-liquidation cluster):** the next 4 hours rose in all 9 cells.

| Long-liq cluster broken | 0.5% | 1% | 2% |
|---|---|---|---|
| BTC | +0.22% / 66% (73), t 1.3 | +0.17% / 64% (42) | +0.23% / 78% (18) |
| ETH | +0.24% / 60% (117), t 1.7 | +0.13% / 55% (65) | +0.17% / 70% (23) |
| SOL | +0.37% / 66% (111), t 2.7 | +0.51% / 73% (66), t 2.8 | +0.81% / 84% (19), t 2.8 |

Consistent sign, small after costs on BTC/ETH (+0.02% to +0.13% net), one regime (BTC fell 87k → 55k over the
window), overlapping thresholds (the three columns share events). **Hypothesis, not an edge**: logged in [[Ideas]]
for a proper spec, walk-forward and Monte Carlo. Short-liq breaks (squeeze then fade) showed no symmetric effect.

**"Magnet" (price travels to the bigger cluster):** not supported. Hourly, with both sides' largest clusters known,
the nearer one was touched first 71–80% of the time. When the bigger cluster was the farther one, it was touched
first 24.1% (BTC), 30.7% (ETH), 26.6% (SOL), against 20.5%, 28.7%, 26.8% for "the farther side" in general. When the
bigger side was 2×+ larger the coins disagreed (16%, 59%, 29%). Distance explains the path, not size.

## Objective detection rule
- `long_cluster(X)` = nearest price below where a 0.3% window holds ≥ X of OI; `short_cluster(X)` above.
- Sweep-reclaim long: low ≤ long_cluster and close > it. Flush: low ≤ long_cluster and close ≤ it.
- Not in the strategy DSL yet: the backtest engine has no open-interest input. Adding one is the next step if the
  flush idea is specced.

## Parameters
Leverage mix and MM (assumptions), band 0.3–5%, window 0.3%, threshold X, horizon 4h, cost 0.11%.

## Variants and where schools disagree
- Vendors (LuxAlgo: "a tendency, not a rule"; many clusters are never reached) vs "the map told you where BTC would
  bounce" posts (anecdotes, no study).
- Model vs observed: Hyperliquid on-chain positions are real but one venue; OI-based maps cover the big CEXs but
  guess leverage and side.
- Research: a 2025 preprint on seven Binance BTC cascades found no metric that warned before all of them (precursors
  work at the population level, not per crash). No peer-reviewed evidence that market makers deliberately hunt stops
  was found (search 2026-11-25).

## Pitfalls
- Leverage mix sets where peaks appear: with this mix the single largest cluster is almost always the 25x tier,
  ~3.2% away (median), and was touched only 27 times in 6 months. Use the *nearest significant* cluster, not the
  global maximum.
- One venue's OI is part of the market; a hedge or basis trade looks like leverage.
- New OI has both a long and a short side; the map cannot tell which side was the aggressive one.

## Data required
Perp 5-minute OHLC and open interest (Bybit, free).

## Used by
Chart → Liquidations side panel; trade-planner `level-mapper` (as context for stops); [[Liquidity Sweep]] (the bar
pattern), [[Absorption]], [[Cumulative Volume Delta]] (to see who was forced).

## Sources
Bybit / Binance / OKX public API checks (2026-11-25); TradingView open-source liquidation-heatmap scripts (method
descriptions); Glassnode Research "Pressure Points: Liquidation Heatmaps & Market Bias"; Elliptic on leverage and
cascades; LuxAlgo "Liquidation Clusters"; arXiv 2608.03616 (cascade branching); Garcia Seuma preprint via CryptoSlate.
Search date 2026-11-25.


## 2026-12-05 evidence review: cascades in the literature
Liquidation cascades are forced margin closes, not resting stop orders. Preprints on the 10 October 2025 event and on seven perpetual-futures cascades
(arXiv 2602.15182, 2512.01112, 2607.27070) and the stop-clustering evidence from FX (Osler 2003, 2005) are summarised in [[Liquidity Sweep]], section
2026-12-05. None of it shows that a stop placed beyond a liquidation level earns more. Early-warning signals were found to differ from event to event
(Garcia Seuma, arXiv 2607.27070, abstract title only).
