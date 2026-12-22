# WORLD lab: versions fixed before any result (2026-12-22)

Design 2004-01-01 to 2017-12-29. Choose on odd quarters, check on even ones. Sealed 2018-01 to 2026-11, not downloaded yet.
Contamination, stated now: D-176 read weekly DIRECTION of 19 of these markets out of sample 2009-2026 (no edge), D-168 read
macro gauges 2007-2026. No multi-asset trend, carry or allocation book has been run here on any year. I also know in outline
what markets did after 2018 (2020 crash, 2022 bond fall, gold rise), so the ETF list is set by rule: the most traded ETF of
each block alive in 2007. Not rerun: NQ/ES noise band, ORB, silver bullet, LIT, V36, sentiment gauges.

Shared rules: decided on the close of day t, filled at the close of t+1; cost 0.05% a side; 0.5%/yr borrow on shorts;
T-bill + 1.5% on exposure above 1x; all figures are excess over T-bills; book scaled to 10% trailing volatility, 4x cap.

| Family | Versions |
|---|---|
| A trend, 23 ETFs, equal risk to equity, bond, commodity, currency blocks | sign of 12m; mean sign of 1/3/12m; mean sign of 3/6/12m; each long-short and long-flat, monthly (6); the blend 1/3/12 weekly, both (2) |
| B risk parity, same ETFs, no signal: the honest control for A long-flat | equity+bond+commodity (1) |
| C trend tilt: risk parity x (0.5 + 0.5 x trend) | 1 |
| D carry: bond slope and currency rate gaps; trend + carry half each | 2 |
| E five-asset rotation SPY EFA IEF GLD VNQ above the 10-month average (Faber 2007) | equal weight, inverse vol (2) |
| F sector and country momentum 12-1 months, top third minus bottom third; top third minus own average | 4 |
| G overnight SPY, QQQ; turn of the month (last day to day +3) SPY, 4-ETF; pre-FOMC day SPY | 5 |
| H index ETF pullback: close in the lowest fifth of the day's range, above the 200-day average, exit next close / close above prior high | 2 |
| I volatility-jump cut on the best books (VIX +20% in a day or VIX above VIX3M: half size), against random cuts of equal length | 2-6 |

## Added after the sealed read of F1 and F2, before running (ideas sent by the lead from the web lab)
Both finalist places are used, so these get design years only (2003 to 2017). A survivor goes to the lead as a proposal.
The rebalancing paper's sample (1997-2023 per Duke's summary) covers our design years too, so design is not unseen evidence.
- **K rebalancing front-run.** 60/40 SPY/TLT. Calendar: drift of the stock weight since the last month end, last 5 trading days of
  a month. Threshold: mean drift of five portfolios that rebalance at 0.5, 1, 1.5, 2, 2.5 points. The next day's return
  (SPY; SPY less TLT) after stocks are underweight minus after overweight. Filled at the signal close, the kindest case. 4 versions.
  Kill: spread under 20 bp or |t| under 2.
- **L auction cycle.** IEF around 10-year and TLT around 30-year auctions: long from the auction close for 5 days; short the 5 days before.
  Each against the mean of windows starting on the same weekday with no such auction inside. 4 versions. Kill: under 10 bp after 10 bp cost.
