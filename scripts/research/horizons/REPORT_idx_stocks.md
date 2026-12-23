# IDX stocks: how far, and which way (2026-12-24)

**Result.** The ranges work for 1 day, 1 week and 1 month. For 3 months, 1 year and 3 years they beat the baselines too, but there are fewer than ten
separate periods to judge them on. **No span has a direction edge**, neither for "will it rise" nor for "will it beat the IHSG".

Rules: `PREREG.md`, IDX amendments 1 to 3. Code: `idx_stocks.py`, `fetch_idx_long.py`, `src/lemma/research/stock_horizons.py`. Fitted file:
`config/horizons/idx_stock.json`. Raw output: `data/results/research/horizons/idx_*`.

## Periods and versions
- 1 day to 3 months: exchange summaries 2020-01-02 to 2026-12-23. Design = outcomes ending by 2024-06-30; test = forecasts from 2024-07-01.
- 1 and 3 years: Yahoo, 2000 to 2026, stocks listed today only. Design = outcomes ending by 2016; test = forecasts from 2017. Also scored on the exchange
  data with delisted names.
- Range: 54 mixes x 4 group layouts x 6 spans, then 4 own-history weights for each group: about 1,400 settings, run twice (the
  first run showed a fault in a baseline, amendment 2). Direction: 8 versions x 4 spans x 2 targets = 64.
- The test was read once. A first start crashed before printing any number. Rounds 18 to 20 had read parts of the same months with other rules.
- Groups chosen: slow daily volatility under 2.5% (calm), 2.5 to 4% (middle), above (wild). The gain over one group is only 0.08%.

## Ranges, test (all groups)
"Gain" = lower quantile loss. Both gains have a 90% bootstrap interval above zero at every span.

| Span | Forecasts | Separate periods | Gain over B0 (own past moves) | Gain over B1 (fast volatility) | 80% band held | Verdict |
|---|---|---|---|---|---|---|
| 1 day | 165,071 | 592 | 4.9% | 1.2% | 78.5% | pass |
| 1 week | 123,555 | 118 | 4.5% | 1.5% | 78.9% | pass |
| 1 month | 96,193 | 28 | 4.7% | 3.4% | 76.7% | pass |
| 3 months | 43,967 | 9 | 5.9% | 7.1% | 75.1% | few; wild fails at 73.4% |
| 1 year (survivors) | 116,008 | 9 | 8.7% | 12.4% | 78.5% | few; wild fails at 73.7% |
| 3 years (survivors) | 78,461 | 3 | 12.1% | 18.3% | 79.1% | few; wild fails at 74.7% |
| 1 year, exchange data with delisted | 93,792 | about 6 | 8.7% | 12.2% | 77.4% | check only |
| 3 years, exchange data with delisted | 52,580 | about 2 | 9.7% | 12.7% | 76.1% | check only |

By group, band held at 1 day / 1 week / 1 month / 3 months: calm 80.0 / 80.0 / 78.6 / 77.4, middle 79.3 / 79.7 / 77.2 / 75.6, wild
77.0 / 77.6 / 75.2 / 73.4. Bands run slightly narrow, more so for wild stocks and longer spans.

## Direction, test (all groups)
| Span | Target | Did it | Hit | Commoner side | Brier gain [90%] | Verdict |
|---|---|---|---|---|---|---|
| 1 day | rise | 36.4% | 63.59% | 63.59% | 1.33% [1.08, 1.58] | no edge in hits |
| 1 day | beat IHSG | 46.7% | 53.19% | 53.33% | 0.43% [0.27, 0.57] | no edge in hits |
| 1 week | rise | 41.1% | 58.83% | 58.87% | 1.45% [1.15, 1.73] | no edge in hits |
| 1 week | beat IHSG | 46.6% | 53.24% | 53.37% | 0.78% [0.70, 0.86] | no edge in hits |
| 1 month | rise | 43.7% | 56.21% | 56.29% | 1.47% [1.14, 1.78] | no edge in hits |
| 1 month | beat IHSG | 48.4% | 51.50% | 51.60% | 0.96% [0.74, 1.17] | no edge in hits |
| 3 months | rise | 44.5% | 54.84% | 55.47% | 1.32% [0.87, 1.78] | few, no edge |
| 3 months | beat IHSG | 53.7% | 46.35% | 53.65% | 0.99% [0.43, 1.51] | few, no edge |
| 1 year | rise | 56.8% | 43.75% | 56.80% | 0.42% [0.10, 0.59] | few (2 blocks), no edge |
| 1 year | beat IHSG | 63.6% | 36.39% | 63.60% | 0.68% [-0.24, 2.41] | few (2 blocks), no edge |

**The Brier gain is mostly not skill (`control`, run after the test).** The baseline trusts each stock's own past share of rises too much. Blending it
with the plain group share instead of the model gives most of the same gain. What the model adds on top of that, for "rise": 1 day
0.51% [0.33, 0.71], 1 week 0.14% [0.06, 0.22], 1 month 0.08% [-0.05, 0.21], 3 months -0.05% [-0.33, 0.24]. For "beat the IHSG" it adds nothing at any
span. At 3 months the fifth of stocks with the highest stated chance rose 42% of the time and the lowest fifth 52%.

On design years a group weight of 40 for the usual share beat the 10 in the plan at all four spans (by 0.23 to 0.55%). It is in the file as `k_up`.

**Profit yield and surprise** (research reading) changed the Brier gain by 0.03 points or less up to 3 months.

"Not a rise" is not "a fall": 22 to 29% of one-day outcomes are an unchanged close. The file carries that share as `flat`.

## For a trading strategy
- Use the ranges for stop width and size. A stop inside the 1-day 50% band is inside ordinary noise.
- Looked at after the test, so a lead at most: ranking stocks by the model's chance of beating the IHSG found nothing to buy. Over 1 month
  the top tenth trailed the average stock by 2.3 points (90% interval -3.6 to -1.1), and by 0.9 (-1.8 to 0.0) among stocks trading Rp 5 bn or more a day. A few big winners
  sit among the stocks with a low chance of rising, so the chance of a rise is the wrong thing to rank by.

## Data faults
- The exchange's open is zero on 92 to 95% of rows until 2024 and 34 to 43% after. No open is used here.
- 10 to 12% of rows have no trade from 2021-11 on, 9 to 23% a month in 2020-01 to 2021-11. 115 closes in 2024 moved more than 36% in a day; those sampled are Rp 1 to 3 stocks, where one tick is that large.
- Corporate actions: 171 stock-days since 2021-11-23 where the reference price differs from the last close by over 0.5%, back-adjusted. The result equals `brief.data.official_panel` to
  rounding. Cash dividends are not added, so long ranges leave them out.
- Yahoo's long history: 202 days dropped (under a fifth of stocks traded), 936 moves beyond the price limits set to zero, most before 2009.
- Stocks that stop trading: rules in amendment 1. Removed before the outcome: 0.004% of 1-month, 0.05% of 1-year and 0.4% of 3-year outcomes. No trade
  on the outcome day: 1.3% (1 day) to 8.6% (3 years); those carry the last price, though a holder could not have sold.

## Unproven
- 3 months and longer: too few separate periods. 3 years rests on survivors before 2020.
- 2.5 test years are one market climate, and stocks move together, so 165,071 forecasts are far fewer independent facts.
- The 1-year and 3-year group limits use today's rules on old Yahoo prices. Nobody else has rebuilt this study yet.
