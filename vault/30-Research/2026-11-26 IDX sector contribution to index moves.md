---
type: research
status: draft
market: idx
tags: [research, idx, sectors]
source: claude
updated: 2026-11-26
---
# IDX sector contribution to index moves (2026-11-26)

Question: which IDX sectors move the whole market, how much each one weighs, and does any sector (or any overseas
price) tell you something about the next IHSG session? Concept: [[Sector Contribution]]. Market: [[IDX]]. Breadth
background: [[Market Breadth]]. Re-run: `.venv/bin/python scripts/research/idx_sector_contribution.py`.

## Verdict
- **The index is a handful of stocks, not eleven sectors.** The top 15 stocks (40.7% of market cap) explain 58.7% of the
  daily variance of the cap-weighted market. The top 5 explain 36.1%. BREN alone explains 12.8% with a 3.5% weight. Check
  BREN, BBCA, TPIA, BBRI, AMMN before you read the index.
- **Two sectors move the market more than their weight: Infrastructures (20.5% of variance, 12.7% average weight, beta
  1.45) and Basic Materials (19.8% vs 13.5%, beta 1.39).** Financials is the biggest weight (31.3% average) but explains
  23.2% and has beta 0.80. Healthcare (0.45) and Consumer Non-Cyclicals (0.62) are the quiet ones.
- **A sector's move today does not predict the IHSG tomorrow or next week.** 3 of 22 tests passed in-sample (1.1 expected
  by chance) and none held out-of-sample with the same sign. Do not trade sector rotation as an index signal.
- **The S&P 500 and VIX move before the IDX open has a small, stable pull on almost every sector. Oil to energy does not
  hold.** S&P 500: positive in all 11 sectors, in-sample t from 1.3 to 6.7, and the same sign out-of-sample in the 9
  sectors with t above 2. But in-sample R-squared is at most 5%. Oil to Energy: t 5.2 in-sample, then the slope turned negative out-of-sample (-0.084) and the in-sample line
  did worse than the mean (OOS R-squared -6.0%). The correlation fell from +0.25 in 2022 to -0.13 in 2026. The newsletter
  claim is not supported on this data.
- **Today breadth is thin everywhere.** 13.2% of 945 stocks sit above their own 50-day average. No sector is above 17%
  (all-stock count). Weakest: Transportation 5.0%, Infrastructures 5.8%, Properties 6.6%. This is a description, not a
  tested signal.

## What was measured
**Data.** Exchange daily stock summary via `edgewise.research.stock.context()`: 1202 sessions, 2021-11-23 to 2026-11-25,
982 tickers (945 with a price on the last day). Returns use the split-adjusted `close`. Market cap = unadjusted
`raw_close` x `listed` shares (checked in `brief/data.py`: `close` is the adjusted series, `raw_close` the raw one).
Overseas series are `ctx.outside`, which holds the last close final at 16:30 Jakarta on each IDX date.

**Sector classification.** IDX-IC `Sektor` from www.idx.id `ListedCompany/GetCompanyProfiles` (one plain request, the same
undocumented API `research/idx_company.py` already uses; 953 companies in 11 sectors; cached at
`data/cache/stock/sector-map.json`). 943 of 945 priced tickers are mapped = 99.54% of the latest total market cap.
The two others (MBMA, GOTOM) and any name not in the file go to "Unclassified" (0.5% of cap now, 0.5-1.4% over the years).
Today's label is applied to all years.

**Method.** Weight of stock i on day t = cap(t-1) / total cap(t-1). Contribution of sector s = sum over its stocks of
weight x return. Sector pieces add up to the cap-weighted market return each day (proved on synthetic data in
`tests/test_quant_sectors.py`). Cumulative contribution = daily contributions summed (return points, not compounded).
Variance share = cov(contribution, market) / var(market); sums to 1. Sector return = contribution / sector weight(t-1).
A stock with no price on a day counts 0.

**Predictive tests.** First 70% of sessions in-sample (to 2025-05-28), last 30% out-of-sample (2025-06-02 to 2026-11-25).
Lead-lag target is the real IHSG return (`ctx.index`). Weekly = non-overlapping 5-session sums. 95% intervals use the
Fisher transform. Outside drivers: for session d only the overseas close final before the IDX open of d is used (US,
oil, gold, copper close after the IDX close of d-1; asserted in the script: bar date < session date for every row;
a repeated bar on a holiday counts as 0). Betas are fitted in-sample; the out-of-sample column re-uses that line.

**Limits.**
- Weights are full market cap; the IHSG is free-float adjusted and capped. See validation below.
- Some top names probably have a small free float (e.g. DCII, DNET, BYAN, BREN; free float was not measured here). If so, full-cap weights overstate them against the IHSG.
- Sector labels are today's, not historical. Delisted names are as good as the exchange files.
- 77 outside-driver cells and 22 lead-lag tests: some false positives are expected. S&P 500 and VIX are correlated with each other.
- Dividends are not adjusted, so returns are price returns.

## Tables
### 1. Sector weights (% of total market cap; year-end session, last column 2026-11-25)
| Sector | 2021 | 2022 | 2023 | 2024 | 2025 | now |
|---|---|---|---|---|---|---|
| Financials | 38.9 | 35.7 | 32.0 | 28.7 | 22.0 | 30.7 |
| Energy | 6.4 | 14.8 | 12.1 | 14.2 | 16.3 | 13.0 |
| Infrastructures | 10.0 | 8.5 | 16.1 | 16.2 | 17.3 | 11.1 |
| Basic Materials | 11.3 | 10.0 | 14.0 | 15.1 | 14.5 | 11.4 |
| Consumer Non-Cyclicals | 12.5 | 11.9 | 9.4 | 8.4 | 7.4 | 10.8 |
| Technology | 4.6 | 4.2 | 3.2 | 2.9 | 5.6 | 5.5 |
| Industrials | 4.5 | 4.2 | 3.3 | 3.0 | 4.3 | 4.8 |
| Properties & Real Estate | 2.9 | 2.7 | 2.9 | 4.2 | 4.7 | 4.2 |
| Consumer Cyclicals | 3.7 | 3.4 | 3.1 | 3.5 | 3.8 | 4.0 |
| Healthcare | 3.1 | 3.1 | 2.2 | 2.3 | 3.0 | 3.5 |
| Transportation & Logistics | 0.6 | 0.6 | 0.4 | 0.3 | 0.6 | 0.7 |
| Unclassified | 1.4 | 0.9 | 1.3 | 1.2 | 0.5 | 0.5 |

Financials lost 17 points of weight from 2021 to 2025 and regained 9 in 2026. Total market cap is 8,826 trillion rupiah now against 14,377 on 2025-08-28.

### 2. Contribution to the cap-weighted market return (return points, summed daily)
2021 starts 2021-11-24; 2026 is to 2026-11-25.

| Sector | full | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | last 20 | last 60 |
|---|---|---|---|---|---|---|---|---|---|
| Basic Materials | -0.3 | 0.0 | 0.2 | 4.4 | 2.2 | 3.4 | -10.6 | -2.2 | -5.3 |
| Consumer Cyclicals | -1.2 | 0.1 | 0.1 | -0.1 | 0.1 | 1.0 | -2.4 | -0.1 | -1.2 |
| Consumer Non-Cyc. | -1.9 | -0.8 | 0.8 | -0.4 | -0.5 | 0.8 | -1.8 | 0.0 | -1.4 |
| Energy | 6.4 | 0.5 | 9.0 | -0.4 | 2.4 | 6.0 | -11.1 | -1.0 | -4.7 |
| Financials | -1.9 | -0.7 | 2.2 | 3.4 | -1.6 | -0.2 | -5.1 | 1.2 | -2.6 |
| Healthcare | -0.2 | 0.0 | 0.2 | -0.4 | 0.2 | 1.3 | -1.5 | -0.2 | -0.8 |
| Industrials | -0.1 | -0.3 | 0.3 | -0.1 | -0.2 | 2.1 | -1.9 | 0.1 | -0.3 |
| Infrastructures | -0.5 | 0.1 | -0.6 | 8.5 | 1.5 | 4.8 | -14.8 | -0.9 | -5.4 |
| Properties | 0.2 | -0.3 | 0.0 | 0.6 | 1.4 | 1.3 | -2.7 | -0.3 | -1.0 |
| Technology | -4.9 | -0.2 | -5.2 | -0.4 | -0.2 | 4.7 | -3.6 | -1.1 | -2.7 |
| Transportation | -0.4 | 0.1 | -0.1 | -0.1 | -0.1 | 0.1 | -0.2 | 0.0 | -0.2 |
| Unclassified | -0.7 | 0.1 | -0.4 | -0.2 | 0.1 | 0.0 | -0.2 | 0.0 | -0.2 |
| **Market (sum)** | **-5.4** | -1.4 | 6.6 | 14.8 | 5.2 | 25.5 | -56.0 | -4.5 | -25.8 |

In 2026 the three largest drags are Infrastructures (-14.8), Energy (-11.1) and Basic Materials (-10.6): 65% of the
market's -56 points. In the last 20 sessions only Financials (+1.2) and Industrials (+0.1) added.

### 3. Who moves the index day to day (variance share, % of daily market variance)
| Sector | variance share | average weight | ratio |
|---|---|---|---|
| Financials | 23.2 | 31.3 | 0.7 |
| Infrastructures | 20.5 | 12.7 | 1.6 |
| Basic Materials | 19.8 | 13.5 | 1.5 |
| Energy | 13.7 | 12.6 | 1.1 |
| Consumer Non-Cyc. | 5.8 | 9.9 | 0.6 |
| Technology | 4.8 | 5.0 | 1.0 |
| Industrials | 3.5 | 3.9 | 0.9 |
| Properties | 3.3 | 3.4 | 1.0 |
| Consumer Cyclicals | 2.9 | 3.5 | 0.9 |
| Healthcare | 1.3 | 2.7 | 0.5 |
| Unclassified | 0.6 | 1.1 | 0.6 |
| Transportation | 0.5 | 0.5 | 1.0 |

Top 15 single stocks (weight is the latest cap share; variance share is full-sample):

| Stock | Sector | weight % | variance share % |
|---|---|---|---|
| BREN | Infrastructures | 3.5 | 12.8 |
| BBCA | Financials | 8.1 | 7.1 |
| TPIA | Basic Materials | 1.2 | 6.2 |
| BBRI | Financials | 5.2 | 5.1 |
| AMMN | Basic Materials | 2.6 | 4.8 |
| BMRI | Financials | 4.2 | 4.0 |
| DSSA | Energy | 1.3 | 3.4 |
| BRPT | Basic Materials | 0.7 | 2.5 |
| TLKM | Infrastructures | 2.3 | 2.2 |
| DCII | Technology | 3.9 | 2.0 |
| BYAN | Energy | 3.6 | 2.0 |
| CUAN | Energy | 0.4 | 1.8 |
| PANI | Properties | 0.7 | 1.7 |
| MORA | Infrastructures | 0.5 | 1.6 |
| ASII | Industrials | 2.5 | 1.6 |
| **Top 15** | | 40.7 | **58.7** |

### 4. Validation: reconstruction against the real index
Reconstructed cap-weighted return vs the daily close-to-close return of `ctx.index` (1201 sessions).

| Measure | Value |
|---|---|
| Daily correlation | 0.974 |
| Beta of reconstruction on index | 0.979 |
| Tracking error (annualised daily difference) | 4.1% |
| Mean difference (annualised) | +2.4% a year (reconstruction higher) |
| Cumulative, whole period | reconstruction -12.6%, index -22.2% |

By year (correlation; reconstruction vs index): 2021 0.999 (-1.5% vs -1.4%), 2022 0.976 (6.1% vs 4.1%),
2023 0.956 (15.5% vs 6.2%), 2024 0.938 (4.3% vs -2.7%), 2025 0.971 (26.5% vs 22.1%), 2026 0.988 (-45.1% vs -39.9%).
The reconstruction follows the day-to-day moves well (0.97) but is not the index: it drifts 2.4 points a year higher,
by 9 points over 2023 and 7 points over 2024, because full-cap weights are not the exchange's free-float weights. Treat
sector shares as a good guide, not as the IHSG's official attribution.

### 5. Sector beta and up/down days
Market = reconstructed. Best/worst = the market's top and bottom 10% of days (market mean +1.74% and -2.24%).

| Sector | beta | mean return on best days % | on worst days % |
|---|---|---|---|
| Infrastructures | 1.45 | 2.76 | -3.18 |
| Basic Materials | 1.39 | 2.56 | -3.23 |
| Energy | 0.98 | 1.68 | -2.24 |
| Industrials | 0.88 | 1.53 | -1.93 |
| Properties | 0.85 | 1.45 | -2.05 |
| Transportation | 0.85 | 1.28 | -1.94 |
| Technology | 0.83 | 1.66 | -1.95 |
| Consumer Cyclicals | 0.81 | 1.21 | -1.98 |
| Financials | 0.80 | 1.35 | -1.60 |
| Consumer Non-Cyc. | 0.62 | 0.93 | -1.43 |
| Healthcare | 0.45 | 0.54 | -0.91 |

Infrastructures and Basic Materials lose more than the market on its worst days (-3.2% vs -2.2%) and gain more on its
best. Financials and the two defensive sectors lose less.

### 6. Lead-lag: sector return, then the IHSG return one block later
Correlation r with 95% interval. In-sample (IS) n=840 days / 168 weeks; out-of-sample (OOS) n=360 days / 71 weeks.

| Sector | day IS r | day OOS r | week IS r | week OOS r |
|---|---|---|---|---|
| Basic Materials | -0.103 (sig.) | +0.069 | +0.019 | +0.120 |
| Consumer Cyclicals | -0.066 | +0.081 | -0.029 | +0.162 |
| Consumer Non-Cyc. | -0.050 | +0.053 | -0.022 | -0.040 |
| Energy | -0.097 (sig.) | +0.093 | -0.039 | +0.247 (sig.) |
| Financials | +0.011 | +0.070 | -0.102 | -0.058 |
| Healthcare | -0.009 | +0.051 | +0.038 | +0.052 |
| Industrials | -0.032 | +0.076 | -0.027 | +0.098 |
| Infrastructures | -0.047 | +0.115 (sig.) | -0.008 | +0.147 |
| Properties | -0.040 | +0.076 | +0.034 | +0.071 |
| Technology | +0.009 | +0.039 | -0.197 (sig.) | +0.030 |
| Transportation | +0.004 | +0.017 | -0.021 | +0.033 |

"sig." = the 95% interval excludes 0. In-sample: 2 of 11 daily and 1 of 11 weekly (0.6 expected each). The signs reverse
out-of-sample: 8 of 11 daily in-sample correlations are negative, all 11 out-of-sample are positive. No sector is
significant in both halves with the same sign. A shift that hits every sector at once looks like a change in the
market's own autocorrelation, not a sector effect (the market's own autocorrelation was not tested here).

### 7. Overseas drivers of the next session's sector return
In-sample beta = sector % per +1% in the driver, with t-stat; OOS R2 = the in-sample line applied to the last 30%.
n = 840 in-sample, 360 out-of-sample sessions. Each sector return is regressed on the move that was final before
the IDX open (S&P, VIX, oil, gold, copper, USDIDR, US 10-year as `ctx.outside` gives them).

| Sector | Oil beta (t) | Gold | Copper | USDIDR | S&P 500 | VIX | US10y |
|---|---|---|---|---|---|---|---|
| Basic Materials | 0.04 (1.5) | 0.19 (3.1) | 0.16 (4.0) | 0.13 (1.2) | 0.23 (4.5) | -0.03 (-3.8) | -0.02 (-0.6) |
| Consumer Cyclicals | 0.01 (0.7) | 0.08 (1.9) | 0.05 (2.0) | 0.01 (0.1) | 0.22 (6.7) | -0.03 (-5.8) | 0.02 (0.9) |
| Consumer Non-Cyc. | -0.02 (-1.5) | 0.01 (0.3) | 0.02 (0.9) | 0.08 (1.5) | 0.15 (6.1) | -0.02 (-5.0) | 0.01 (0.4) |
| Energy | 0.11 (5.2) | 0.13 (2.5) | 0.13 (3.8) | -0.03 (-0.4) | 0.06 (1.3) | -0.02 (-2.5) | -0.02 (-0.9) |
| Financials | 0.00 (0.2) | 0.03 (0.7) | 0.01 (0.5) | 0.01 (0.2) | 0.18 (5.5) | -0.02 (-3.4) | -0.01 (-0.4) |
| Healthcare | -0.02 (-1.7) | 0.03 (1.0) | 0.01 (0.6) | 0.02 (0.3) | 0.10 (3.5) | -0.01 (-3.4) | -0.01 (-0.7) |
| Industrials | 0.07 (3.4) | 0.09 (1.9) | 0.11 (3.7) | 0.00 (0.0) | 0.14 (3.6) | -0.02 (-3.0) | 0.00 (0.1) |
| Infrastructures | 0.01 (0.2) | 0.17 (2.3) | 0.05 (1.1) | 0.07 (0.5) | 0.09 (1.4) | -0.01 (-0.8) | -0.05 (-1.4) |
| Properties | 0.02 (0.7) | 0.06 (1.0) | 0.11 (3.0) | -0.09 (-0.9) | 0.19 (4.0) | -0.02 (-3.2) | 0.00 (-0.1) |
| Technology | 0.03 (0.8) | 0.06 (0.7) | 0.10 (1.9) | 0.28 (2.0) | 0.27 (3.8) | -0.02 (-2.2) | -0.01 (-0.3) |
| Transportation | 0.07 (3.2) | 0.04 (0.8) | 0.10 (3.2) | -0.08 (-0.9) | 0.25 (6.1) | -0.02 (-3.9) | 0.05 (2.3) |

In-sample R-squared never exceeds 5.0% (Consumer Cyclicals on the S&P 500). 27 of 77 cells had |t| above 2 in-sample
and the same slope sign out-of-sample; 26 of the 27 involve the S&P 500, VIX, copper or gold. Chance alone would give
about 2 (the cells are correlated, so this is rough).

The oil to energy claim, by itself:

| Measure | Value |
|---|---|
| In-sample beta (Energy % per +1% oil) | 0.110, t 5.2, R-squared 3.1% |
| Out-of-sample slope | -0.084 |
| Out-of-sample R-squared of the in-sample line | -6.0% (worse than the mean) |
| Full-sample correlation of oil with the next Energy return | +0.036 [-0.021, +0.092] |
| Correlation by year | 2022 +0.25, 2023 +0.17, 2024 +0.11, 2025 +0.02, 2026 -0.13 |

Oil did lead Energy in 2022-2023 on this data and the link has faded since. Gold and copper keep their positive sign for
Energy out-of-sample (slopes 0.121 and 0.141) with R-squared about 1-2%. Basic Materials follows copper and gold with
stable signs.

### 8. Breadth by sector today (% of stocks above their own 50-day average)
| Sector | all stocks % (n) | liquid only % (n) |
|---|---|---|
| Whole market | 13.2 (945) | 20.5 (88) |
| Healthcare | 17.1 (41) | 100 (1) |
| Consumer Non-Cyc. | 16.7 (132) | 53.8 (13) |
| Financials | 16.2 (105) | 57.1 (7) |
| Consumer Cyclicals | 16.1 (155) | 16.7 (6) |
| Energy | 15.7 (89) | 9.5 (21) |
| Technology | 13.6 (44) | 0.0 (3) |
| Basic Materials | 13.4 (112) | 11.1 (18) |
| Industrials | 10.8 (65) | 25.0 (4) |
| Properties | 6.6 (91) | 0.0 (3) |
| Infrastructures | 5.8 (69) | 0.0 (11) |
| Transportation | 5.0 (40) | none |

"Liquid" uses the Brief's liquidity mask on the last day (88 stocks pass); sector rows with 1 to 7 stocks are noise.

## What it does not show
- It does not show that a sector move **causes** an index move. The contribution is accounting: a big stock rising
  is also a sector rising.
- It does not give the IHSG's official attribution. Weights are full market cap; the reconstruction drifts +2.4% a year from
  the index (daily correlation 0.974).
- Sector rotation and outside-price effects are not tradable edges here. R-squared is at most 5%, no costs or tradable
  entries were modelled, and nothing was run as a backtest.
- Breadth today was described, not tested as a predictor.
- Sector labels are today's, and no history of reclassifications or free-float figures was available (free data only).
- A different split date or a different sector scheme (Yahoo sectors cover only 45 stocks in the cache) was not tried.
