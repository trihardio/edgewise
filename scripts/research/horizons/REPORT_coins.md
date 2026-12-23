# One coin, a day to three years: what was measured (2026-12-24)

Rules: PREREG.md, amendments C1 to C3. Code: `coins.py` (`build`, `design`, `young`, `test`, `fit`). Fitted file: `config/horizons/coin.json`.
Row files and tables: `data/results/research/horizons/coins_*`.

## Result
- **Range:** 1 day, 1 week, 1 month and 3 months pass the written marks. The gain over "fast volatility alone" is 0.0 to 0.9% and its
  90% interval includes zero, so what is proven is that the 80% band holds about 80% on average, not that this model is better than a simple one.
- **Direction:** no span passes, neither "will it rise" nor "will it beat Bitcoin". Nothing is called.
- **1 and 3 years:** 4 and 1 separate test periods. Volatility alone, centred on today's price, no chance shown, marked "few".
- **Coins under 120 days old:** the range held on 1 day, 1 week and 1 month. 3 months failed (73.6%) and is not shown.

## Setup
- 571 coins that were ever in the monthly top 250 by 30-day volume, plus three early pairs; 590 lives after splitting at gaps, 208 of them dead.
  Fitted and scored on coins in that month's list with 120 days of history. Forecast every fifth day.
- Design: outcomes finished by 2022-06-30 (forecasts from 2018, scored from 2019). Test: forecasts from 2022-07-01, outcomes to 2026-11-27, read once.
- History cut to 1,210 days a coin, as on the page. A delisted coin keeps its last traded price to the end of the span.
- **Versions tried:** 2,950 range fits (59 mixes, k and shapes x 10 families in four schemes x 5 spans), 320 direction fits (8 signal sets x
  2 ridges x 2 questions x 5 spans x pooled or by age), 4 weights for short histories. Every choice was made on design.
- Chosen: one family, family numbers only (k = 1e9, so a coin's own past quantiles are not used), middle at today's price.
  Mixes: 1d 0.7 fast + 0.3 all; 1w 0.35 fast + 0.65 slow; 1m 0.1 fast + 0.15 medium + 0.75 all; 3m 0.2 fast + 0.8 all.

## Range on the test
Gain = lower quantile loss, in percent. "low" = lower end of the 90% block-bootstrap interval. "Pooled" baselines use all coins' past
instead of the coin's own; they were added for information and are not part of the pass mark.

| Span | Forecasts | Periods | 80% band held | Gain over B0 (low) | Gain over B1 (low) | Over B0 / B1 pooled | Pass |
|---|---|---|---|---|---|---|---|
| 1 day | 76,634 | 1,606 | 79.0% | +2.1 (+1.3) | +0.2 (-0.4) | +1.8 / -0.1 | yes |
| 1 week | 76,387 | 229 | 80.9% | +1.3 (+0.3) | +0.0 (-1.0) | +1.1 / -0.1 | yes |
| 1 month | 75,153 | 53 | 80.0% | +0.7 (-2.2) | +0.2 (-2.4) | -0.9 / -0.9 | yes |
| 3 months | 72,216 | 17 | 78.9% | +3.4 (-4.8) | +0.9 (-6.2) | -2.6 / -3.8 | yes |
| 1 year (plain) | 59,207 | 4 | 85.1% | +17.9 (-4.8) | +12.6 (-2.4) | +6.3 / +3.8 | few |
| 3 years (plain) | 24,912 | 1 | 93.6% | +42.0 | +42.8 | +42.0 / +42.8 | few |

The fitted 1-year and 3-year ranges, which the plain ones replaced before the test, held 68.1% and 63.5%.

**The pooled baselines win at 1 and 3 months** because they kept the falling middle of past coin moves, and coins kept falling. Design chose
a middle of zero. The close landed above the middle only 39% of the time at 1 month and 36% at 3 months: the middle is too high for a falling market.

**The average hides good and bad stretches.** 80% band held, by the year of the forecast:

| Span | 2022 H2 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|
| 1 day | 87 | 83 | 74 | 74 | 81 |
| 1 week | 90 | 87 | 72 | 77 | 83 |
| 1 month | 95 | 91 | 74 | 70 | 75 |
| 3 months | 97 | 92 | 70 | 62 | 82 |
| 1 year | 99 | 97 | 82 | 67 | |

**By the coin's own long-run volatility, known at the forecast** (calm under 7.0% a day, wild over 8.6%), and other groups:

| Span | Calm | Usual | Wild | Under 120 days | 50 to 70 days | Outside the top 250 | Bitcoin | Ethereum |
|---|---|---|---|---|---|---|---|---|
| 1 day | 77 | 82 | 86 | 78 | 79 | 77 | 78 | 76 |
| 1 week | 79 | 85 | 90 | 80 | 84 | 79 | 82 | 79 |
| 1 month | 76 | 87 | 93 | 77 | 77 | 77 | 79 | 76 |
| 3 months | 75 | 86 | 93 | 74 | 72 | 74 | 75 | 76 |
| 1 year (plain) | 81 | 92 | 98 | 76 | 76 | 78 | 91 | 100 |
| 3 years (plain) | 90 | 96 | 99 | 83 | 87 | 90 | 79 | 100 |

For wild coins the range is too wide. `by` in coin.json holds these records, so the page can show the one that fits the coin.

**Delisting.** 0.7% of the 1-month spans, 2.1% of 3-month, 8.8% of 1-year and 29.7% of 3-year ones ran past a delisting. Taking another 50% off at
the delisting moves the held share by at most 3.5 points (3 years, 93.6 to 90.1) and by 0.7 or less up to 3 months.

## A coin with 60 days of history
`hz.parts` gives nothing for "slow" and "all" before day 120, so `hz.view` returns None. `coin_horizons.parts` fills them with the coin's
own average daily variance, blended with the usual coin's (0.00464, 6.8% a day) as if that were 60 more days.

| Test, coins of 20 to 119 days | 1 day | 1 week | 1 month | 3 months |
|---|---|---|---|---|
| held, own average only | 77.8 | 79.5 | 76.4 | 73.1 |
| held, with the usual coin's | 78.1 | 80.3 | 77.4 | 73.6 |
| gain over B0 / B1 | +1.2 / +0.0 | +0.8 / +0.1 | -2.8 / -3.0 | -8.5 / -9.4 |

The blend matters little. The band holds up to 1 month, but at 1 month its loss is above both baselines, so it is a fair width and not a better forecast.

## Direction on the test
Gain = lower Brier score than the base rate, in percent, with the 90% block-bootstrap interval. "Always" = always naming the commoner side.

| Question | Span | Signals | Share yes | Hit | Base rate's hit | Always | Gain (90% interval) | Verdict |
|---|---|---|---|---|---|---|---|---|
| Rise | 1 day | S6 | 46.5 | 51.5 | 51.2 | 53.5 | +0.40 (+0.13, +0.68) | no: hit below "always" |
| Rise | 1 week | S6 | 43.8 | 55.5 | 55.0 | 56.2 | +0.13 (-0.22, +0.51) | no |
| Rise | 1 month | S2 | 39.3 | 57.5 | 57.3 | 60.7 | +0.16 (-0.39, +0.73) | no |
| Rise | 3 months | S2 | 36.2 | 61.0 | 61.0 | 63.8 | -1.12 (-2.32, +0.04) | no |
| Rise | 1 year | S6 | 28.9 | 57.8 | 65.5 | 71.1 | -9.0 (-16.2, -3.4) | few, and worse |
| Beat Bitcoin | 1 day | S1 | 43.3 | 56.5 | 55.5 | 56.7 | +0.57 (+0.41, +0.76) | no: hit below "always" |
| Beat Bitcoin | 1 week | S6 | 38.3 | 61.6 | 60.9 | 61.7 | +0.28 (+0.07, +0.49) | no: hit below "always" |
| Beat Bitcoin | 1 month | S6 | 30.9 | 69.0 | 68.7 | 69.1 | -0.23 (-0.78, +0.33) | no |
| Beat Bitcoin | 3 months | S6 | 22.4 | 77.0 | 77.0 | 77.6 | -1.88 (-3.04, -0.80) | no, worse |
| Beat Bitcoin | 1 year | S3 | 8.8 | 81.2 | 89.3 | 91.2 | -17.8 (-24.4, -9.7) | few, and worse |

S1 = the coin's own trend and volatility; S2 adds Bitcoin's; S6 = the coin against Bitcoin (moves over 1, 3, 12 months, daily volatility, age, volume).
Funding, premium, breadth, momentum rank, the US curve and the VIX lowered or did not help the design score. Three intervals out of ten lie above
zero, but the size is about half a percent of the Brier score and never changes which side to name.

## Leads for a strategy (looked at AFTER the test; not in the plan, no costs, not a result)
- **Coins against Bitcoin.** The average listed coin did worse than Bitcoin by 4.0% a month (90% interval 1.8 to 6.2), in every
  year from 2022 to 2026. On design the fifths averaged +3 to +5% a month the other way, so this is a regime and not a constant.
- **Ranking coins for a month.** The fifth ranked likeliest to beat Bitcoin did better than the last fifth by 2.6% a month (1.4 to 3.9),
  positive in all five years; +1.8% (0.6 to 3.0) among coins with funding data. On design it was +1.2% (-2.6 to +5.1), not proven.
  Calmest fifth less wildest did as well on its own: +3.1% a month (0.6 to 5.7). (Corrected by the independent check: the ranking is not mostly volatility, it leans on
  the coin's own past share of beating Bitcoin and fades when that is refreshed in other months, so do not build on it.) Round 17 found volatility ranks coins but the mean spread was
  about zero, from rare huge winners on the short side. Fees, funding and those winners must be charged first.
- 12 such looks were taken (three spans; perp-only; design; six single signals), so the best of them flatters.

## Data faults
- 684 pairs in the archive; about 110 are tokenised stocks and pegged coins (`AAPLBUSDT`, `USDEBUSDT`, `KGSTUSDT`): left out.
- 13 pairs have a gap over 3 days that hides a swap or a different coin under the same name (LUNA, BNX, QUICK, SUN, COCOS, STRAX, VIDT, DREP, BTCST, CVC,
  FTT, KEY, NBT): each side is its own coin. A holder's swap ratio is not modelled, so the old side ends flat.
- **On the live page** those pairs may still carry the swap as a price jump; coin_horizons does not repair it.
- No zero closes, no repeated days, 5 days with high equal to low. Closes that moved more than 4.5 times in a day (DOGE 2021-01, DEXE 2026-07, HIFI, HYPER,
  GXS, NFP) had heavy volume and stay in.
- Prices end 2026-11-27. The first years are thin: 2 coins in 2017, 18 in 2018, 75 in 2019.
- 208 lives end early. Only 9 delisted coins had a perp still trading 90 days later (median +13%, quartiles -22% and +52%), too few to replace the
  last-price rule.

## Unproven
- Test years are mostly a falling market for coins; design years were mostly a boom. Neither says how the range holds in the other.
- The yearly share of coins that rose and that beat Bitcoin was printed during a data check, before the test was read. No rule changed after it.
- Three design choices sit within 0.1 to 0.3% of the alternatives (family scheme, mixes, weight for short histories).
- The final numbers in coin.json are refitted on all outcomes to 2026-11-27, test years included; the records are the test's own.
- Nobody who did not build it has rebuilt this.
