---
type: concept
status: draft
family: Quant
aliases: ['Sector contribution', 'Index attribution', 'Contribution to return', 'Sector weights', 'Variance share', 'Index concentration']
detector: edgewise.quant.sectors:contribution
tags: [concept, quant, sectors]
source: claude
updated: 2026-11-26
---
# Sector Contribution

## Definition
How much of a cap-weighted market's move each sector (or stock) is responsible for. A sector's **contribution** on a
day is the sum, over its stocks, of the stock's weight times its return. The sector contributions add up to the market
return. Two other numbers sit beside it:
- **Weight**: the sector's share of total market cap.
- **Variance share**: how much of the market's day-to-day variation the sector explains,
  `cov(contribution, market) / var(market)`. These add up to 1.

A sector with a variance share above its weight moves the market more than its size suggests (high beta, or its stocks
move together). Concentration is the same arithmetic applied to single stocks. See [[CAPM and Beta]] for beta and
[[Market Breadth]] for how many stocks take part in a move. Market: [[IDX]]. Measured result: [[2026-11-26 IDX sector contribution to index moves]].

## Objective detection rule
All causal. Day t uses weights known at the close of t-1 (`edgewise/quant/sectors.py`, tested in `tests/test_quant_sectors.py`).
1. Adjusted close per stock for returns; unadjusted close x listed shares for market cap.
2. `weight(i, t) = cap(i, t-1) / sum of caps at t-1` over stocks with a cap.
3. `contribution(s, t) = sum over i in s of weight(i, t) x return(i, t)`. A stock with no price that day adds 0.
4. `market(t) = sum over all s of contribution(s, t)`.
5. Cumulative contribution over a window = the daily values summed (return points, not compounded).
6. `variance_share(s) = cov(contribution_s, market) / var(market)` over the sample; do the same per stock for concentration.
7. Sector return = contribution / sector weight at t-1; sector beta = `cov(sector return, market) / var(market)`.
8. Breadth by sector = share of the sector's stocks whose close is above their own 50-day average (incl. today).

## Parameters
| Parameter | Default | What it does |
|---|---|---|
| `windows` | (20, 60) | Sessions for the recent cumulative contribution. |
| `top` | 15 | Number of single stocks in the concentration list. |
| breadth `n` | 50 | Length of the moving average for breadth. |
| `liquid` | none | Optional mask of stocks counted in breadth. |
| split | 0.7 | Share of sessions in-sample for lead-lag and driver tests (`leadlag`, `outside_drivers`). |
| best/worst `q` | 0.1 | Tail of market days used in `beta_updown`. |
| sector scheme | IDX-IC (11 sectors) | Classification used by `sector_map()`. |

## Variants and where schools disagree
- **Full market cap vs free-float adjusted.** Index providers weight by free-float cap (IHSG also caps weights). Full cap
  is easier to get and overstates tightly held companies. The two differ in IDX: reconstruction vs IHSG shows 0.974 daily
  correlation and a +2.4% a year drift.
- **Weights at t-1 vs weights at t.** Using t-1 is the correct attribution and is causal. Using the weights at t mixes the
  day's own move into the weight.
- **Sector scheme.** IDX-IC (11 sectors, from idx.id) vs Yahoo's sector field (a different grouping; cached for only 45 IDX stocks). The same stock can land
  in different sectors, so sector shares change with the scheme. Only IDX-IC was run.
- **Arithmetic vs compounded contribution.** Daily contributions add exactly each day; over many days compounding makes the sum
  differ from the compounded return. Linked (Carino-style) methods exist and were not used.
- **Variance share vs return contribution.** One tells who moves the index, the other who drove the net result. They differ.

## Pitfalls
- Today's sector label applied to old years hides reclassifications.
- A sector's variance share is mostly its biggest few stocks (on IDX the top 15 stocks give 58.7% of variance).
- Contribution is accounting, not cause: a large stock rising is also its sector rising.
- Sector moves predicting the index is a separate claim and was not supported (see Evidence); do not read a large
  contribution as a signal.
- Suspended or unlisted stocks count 0, which understates the move on days with many halts.
- Dividends are not adjusted in the price series.
- Unclassified names must be kept in the table so the pieces still add to the market.

## Evidence
All from [[2026-11-26 IDX sector contribution to index moves]] (1202 IDX sessions, 2021-11-23 to 2026-11-25, 943 of 945 priced
stocks mapped, 99.54% of cap).
- Weights now: Financials 30.7%, Energy 13.0%, Basic Materials 11.4%, Infrastructures 11.1%. Financials was 38.9% at the end of 2021 and 22.0% at the end of 2025.
- Variance share vs average weight: Infrastructures 20.5% vs 12.7%, Basic Materials 19.8% vs 13.5%, Financials 23.2% vs 31.3%.
- Concentration: top 15 stocks = 40.7% of cap, 58.7% of variance; BREN alone 12.8% of variance at a 3.5% weight.
- Validation: reconstruction vs real index correlation 0.974, tracking error 4.1% a year, +2.4% a year drift.
- Sector return today does not predict the IHSG next day or week (3 of 22 in-sample hits, none held out-of-sample).
- Overseas S&P 500 and VIX moves have a small stable effect on next-session sector returns (R-squared up to 5%). Oil to Energy held in-sample (t 5.2) and failed out-of-sample (R-squared -6.0%).

## Data required
- Daily adjusted close and unadjusted close per stock; listed shares per day (exchange stock summary, `edgewise.research.stock.context()`).
- Sector per ticker: IDX-IC `Sektor` from www.idx.id `GetCompanyProfiles`, cached `data/cache/stock/sector-map.json`.
- For driver tests: overseas closes aligned with `edgewise.brief.data.known_at` and `decision_time`.
- Optional: the composite index close to validate the reconstruction.

## Used by
- `edgewise.quant.sectors` (`contribution`, `daily`, `variance_share`, `breadth`, `validate`, `beta_updown`, `leadlag`, `outside_drivers`, `build`).
- `scripts/research/idx_sector_contribution.py`, which prints every table in the research note.
- Not wired into any bot, workflow or panel yet.

## Connections (2026-11-27)
- **Concentration is the number of bets:** the top 15 stocks give 58.7% of IDX variance. Few effective bets is the point of [[Fundamental Law of Active Management]]. Related: [[Linear Algebra for Trading]].
- **Systematic vs own part:** variance share is the same arithmetic as the CAPM split. See [[CAPM and Beta]] and [[Idiosyncratic Volatility Puzzle]].
- **Lead-lag tests:** the "sector predicts index" and overseas-driver tests rely on returns that cluster in volatility. Volatility-scale first ([[Autocorrelation and Ljung-Box]]). They did not hold out of sample (see Evidence above).
- **Use:** explains who moved IHSG, which is context for an IDX long. Measured (see the research note): no next-day prediction. It cannot back an entry. Not wired into any bot yet.
