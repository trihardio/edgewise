---
type: concept
status: draft
family: Orderflow
aliases: ['PCD', 'CYQ', 'Chip Distribution', 'Cost Distribution', 'Construction Cost', 'Biaya Konstruksi']
detector: edgewise.ta.cost_distribution:position_cost (WINDOW 125, ROWS 100)
tags: [concept, orderflow, volume, cost-basis]
source: claude
updated: 2026-11-24
---
# Position Cost Distribution

## Definition
An estimate of the price at which each share still in circulation was last bought, drawn as a histogram by price
(also called CYQ or chip distribution). It answers "where is the crowd's cost?". It is built from daily bars and the share
count. **No holder records are used**: it is a model of volume, not a count of owners.

Outputs:
- **Average cost:** the share-weighted mean of the distribution. CreepyStocks calls it the "Construction Cost".
- **Profit ratio:** the share of holdings with a cost below the price (Moomoo's definition: "What is position cost
  distribution?"). Edgewise counts holdings at or below the close.
- **Cost range:** the lowest and highest price that still holds shares (`low`, `high`).

**Not a volume profile.** [[Volume Profile]] adds up all volume traded in a range and never forgets any of it. The cost
distribution lets old holdings be *handed over* as new volume trades, so a price level that traded long ago and has
since been churned away fades out.

## Objective detection rule
Method of AlphaViz's open-source TradingView script "Position Cost Distribution" (script 25py1UVB, published 2023-09-20):
1. Cut the window's low-to-high range into rows (100).
2. Start: all shares outstanding sit spread over the **first bar's** high-low range.
3. For each later bar, every price row hands over `volume ÷ shares` of what it holds (`held × (1 − v / shares)`), and the
   bar's volume is added spread evenly over the rows its high-low range touched.
4. After the last closed bar: average cost = `Σ price × held / Σ held`; profit ratio = held at or below the close ÷ held.

The turnover base is **total shares outstanding**, as in the script.

## Parameters
| Name | Default | Notes |
|---|---|---|
| window | 125 daily bars (~6 months) | Results move with the window: see the AYAM check |
| rows | 100 | |
| shares | total shares outstanding | Float gives a different answer: see the AYAM check |
| volume spread | even over the bar's high-low | a bar with no range trades at one price |

## Variants and where schools disagree
- **Total shares vs float** as the turnover base. The script uses total shares.
- **Volume spread inside a bar:** even (this script, and Edgewise) vs a peaked shape around the bar's average price in
  other CYQ implementations (unverified; not checked against a source).
- **Window length** and **row count**: each platform picks its own, so two sites show different "construction costs".
- Profit ratio: "below the price" (Moomoo's wording) vs "at or below" (Edgewise's code).

## Pitfalls
- **An estimate from volume.** It assumes a share bought on a day is still held until volume turns it over. Long-term
  holders who never trade, block trades and crosses are all counted as ordinary volume.
- **Window-dependent.** The start rule (everything spread over the first bar) leaves a ghost of the start; a different window
  start gives a different average.
- **Share count matters.** Wrong or stale shares (splits, rights issues, new listings) change every number. Use total shares;
  the float is clearly wrong here.
- **Causality:** the output as of a closed bar uses only bars up to it, so it is causal. It is not a *rolling* indicator: a
  new window start changes the history. A signal must recompute on closed bars only.
- **Crypto:** circulating supply changes over time, and one venue's volume is only part of the market. Edgewise uses Yahoo's
  `<COIN>-USD` (all-venue volume in USD ÷ close = coins) and drops it when Yahoo's price differs from the venue's by over 5%
  (reused tickers).

## How to read it (common reading, not tested here)
- Price above the average cost: the average holder is in profit; a high profit ratio means little overhead supply.
- A dense cost cluster **below** price is a support candidate; a dense one **above** is overhead supply where holders may
  sell at break-even.
- A wide cost range with a thin top means few trapped buyers; a heavy top means many.

## Measured (2026-11-24, IDX:AYAM, 125 daily bars to 2026-11-20, 4.0B shares, 100 rows)
Check against a CreepyStocks "CSCTA AYAM" report (23 Nov 2026), whose "Construction Cost" is 391.72:

| Setup | Average cost |
|---|---|
| Edgewise: 125 bars, total shares 4.0B (Yahoo) | **391.63** |
| 120 bars | 389.66 |
| float 838.8M as the share base | 481 |
| CreepyStocks report | 391.72 |

The method matches to 0.09 (0.02%). The float is clearly wrong; the window moves the answer by about 2. The report's
structural low 286.28 compares with 289.34 here, the bottom of the cost range.

## Data required
Daily OHLCV and the share count. IDX and US: Yahoo bars and `sharesOutstanding`. Crypto: Yahoo `<COIN>-USD` and
`circulatingSupply`. `1000PEPE`-style tickers are scaled ×1000. A coin with no Yahoo match (PEPE) gets no cost section.

## How Edgewise computes it
`src/edgewise/ta/cost_distribution.py` → `position_cost(df, shares, window=WINDOW, rows=ROWS)`, `WINDOW = 125`,
`ROWS = 100`. It returns `average`, `pct_above`, `profit_ratio`, `low`, `high` and the per-row shares. The research pack
(`src/edgewise/research/pack.py`) calls it and the Research Analyst's report window draws it ([[Decision Log]] D-032).

## Used by
- The research pack (`python -m edgewise pack SYMBOL`, `GET /api/research/pack`). Not used by a strategy yet; no DSL function.

Related: [[Volume Profile]] · [[Auction Market Theory]] · [[VWAP]]

Sources: [AlphaViz, Position Cost Distribution (TradingView)](https://www.tradingview.com/script/25py1UVB-Position-Cost-Distribution/) ·
[Moomoo, What is position cost distribution?](https://cs.us.moomoo.com/hc/en-us/articles/360035399214-What-is-position-cost-distribution)
