---
type: moc
family: Orderflow
tags: [moc, orderflow]
updated: 2026-11-24
---
# Orderflow: concept map

Orderflow reads **who is aggressing** (market orders hitting bids or lifting offers) and **where volume traded**.

> [!warning] Data reality
> True orderflow needs **trade-level (tick) data with aggressor side**.
> - **Crypto**: available. Exchange trade streams and public archives (e.g. Binance aggTrades), via `data.trades`.
> - **US stocks**: needs paid tick data. **IDX**: hard to get at all.
> - From OHLCV alone you only get *approximations* (volume profile from bars, estimated delta). Label them as such.
> - **Exception (found 2026-11-24):** Binance klines carry taker-buy volume, so *bar-level* delta and CVD are real and
>   free there, no tick data needed. The OHLCV estimate `bar_delta()` gets the sign wrong about 1 bar in 3. See [[Delta]].

| Concept | One-liner | Codify as (draft) | Data |
|---|---|---|---|
| [[Delta]] | Aggressive buy volume − aggressive sell volume per bar | Sum of signed trade sizes per bar | trades |
| [[Cumulative Volume Delta]] (CVD) | Running sum of delta; divergence vs price | Cumulative delta; divergence = price HH while CVD LH | trades |
| [[Footprint]] | Bid/ask volume at each price inside each bar | Bin trades by price tick × bar | trades |
| [[Liquidation Heatmap]] | Estimated prices where leveraged perp positions get force-closed | Rising OI × assumed leverage tiers, wiped when traded through (Bybit 5-min) | open interest |
| [[Imbalance (Orderflow)]] | Diagonal ask vs bid ratio ≥ 3:1; stacked = 3+ levels | From footprint cells | trades |
| [[Absorption]] | Heavy aggression with no price progress (passive side absorbs) | High abs(delta) and small range at a level, then reversal | trades |
| [[Exhaustion]] | Aggression fading at an extreme | Declining volume and delta at successive highs/lows | trades |
| [[Volume Profile]] | Volume by price: POC, VAH/VAL (70%), HVN/LVN | Histogram over session/range; value area algorithm | OHLCV (approx.) or trades |
| [[Position Cost Distribution]] | Estimated price each share outstanding was last bought at: average cost, profit ratio, cost range | Volume handed over per bar as shares turn over; even spread over each bar's range (`ta/cost_distribution.py`) | daily OHLCV + share count |
| [[VWAP]] | Volume-weighted average price; anchored VWAP from an event | Cumulative (P×V)/V from the anchor; σ bands | OHLCV |
| [[Order Book and Liquidity Heatmap]] | Resting limit orders by price over time | L2 snapshots aggregated; beware spoofing | orderbook |
| [[Open Interest and Funding]] | Derivatives positioning (crypto) | ΔOI with price → new longs/shorts vs covering | funding/OI |
| [[Liquidations]] | Forced closes cluster at levels (crypto) | Liquidation feed / estimated clusters by leverage | derivatives |
| [[Market Profile]] (TPO) | Time-at-price distribution | 30-min letters → value area, single prints | OHLCV |
| [[Delta Flow Profile]] | Volume profile split into aggressive buying vs selling per row | Taker volume spread over each bar's rows | Binance klines or trades |
| [[Auction Market Theory]] (AMT) | Balance vs imbalance; acceptance vs rejection of value | Value-area overlap, 2-period acceptance, 80% rule (untested) | OHLCV |

Notes with measured figures (2026-11-24, `scripts/concept_figures.py`): [[Delta]], [[Cumulative Volume Delta]],
[[Footprint]], [[Imbalance (Orderflow)]], [[Absorption]], [[Exhaustion]], [[Volume Profile]], [[HVN and LVN]], [[VWAP]],
[[Market Profile]], [[Delta Flow Profile]], [[Auction Market Theory]]. The framework that stacks them:
[[Orochi Framework]].

## Combining with ICT/SMC
Orderflow is the **confirmation layer**: a sweep of liquidity *with absorption* or *CVD divergence* at an
FVG/OB is a higher-quality setup than the zone alone. That is confluence item 5 in the trade planner.
