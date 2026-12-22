# Crypto sleeves lab, round 18 (2026-12-22)

**Verdict: no new passed strategy.** The one finalist, a book ranked on spot buying, hourly skew and residual momentum, failed
its sealed read: Sharpe -0.12 on 2024-01 to 2026-11 against 1.52 in design. Adding it to the Flow Book would have cut the
Sharpe from 1.48 to 0.87. The useful result is a plain trend sleeve on majors. In design it moves against the Flow Book
(-0.21) and earns in the months alts rise. Its family has already read 2024-26, so it is **not validated** and only paper
can judge it.

## 1. Edge map (design 2020-09 to 2023-12; `out/edge_map_top80.csv`, `out/edge_map_top40.csv`)
58 facts, holds of 3, 7 and 14 days, top 80 and top 40: 342 cells. The pair is the top fifth minus the bottom fifth, funding included.

| Facts (top 80) | Pair over cost | t | Correlation with the Flow Book | Reading |
|---|---|---|---|---|
| Hours with net buying, buying in rising hours, 28-day taker share (7d) | 5 to 12x | 2.6 to 4.3 | 0.46 to 0.65 | The Flow Book again |
| Retail long/short ratio, contrarian (14d) | 9.5x | 2.3 | 0.51 with the sign flipped | The Flow Book again |
| Premium over index, contrarian (7d) | 4.5x | 2.9 | 0.57 with the sign flipped | Funding again |
| Spot taker share, 7 or 28 days (14d) | 5 to 8x | 1.8 | 0.21 | Apart, up in all four years but fading: into the blend |
| Hourly skew (14d) | 5.4x | 2.1 | 0.10 | Apart, earned mostly in 2020-21: into the blend |
| Residual momentum, days 30 to 8 (7d) | 3.5x | 1.7 | 0.22 | Apart: into the blend |
| Open interest change, 7 and 30 days (14d) | 0.1 to 0.5x | under 0.4 | about 0 | Dead |
| Spot share of volume, spot minus perp buying (14d) | 0.7 to 2.3x | under 0.5 | -0.40 to -0.06 | Dead |
| Token supply, last or next 30 days (14d) | 5 to 6x | -0.3 | -0.35 to -0.29 | Dead: sign flips between odd and even quarters; 340 days |

## 2. The finalist: spot-flow blend (`FREEZE_blend.md`, `sealed_blend.py`, `out/sealed_blend.txt`)
Long the top fifth, short the bottom fifth, same engine, sizing and costs as the Flow Book.

| | Design 2020-09 to 2023-12 | Sealed 2024-01 to 2026-11 |
|---|---|---|
| Sharpe, 1x / 2x costs | 1.52 / 1.20 | **-0.12 / -0.49** |
| Return a year, max drawdown | +29.9%, 15.8% | -2.1%, 35.3% |
| By year | +37, +49, +16, -2 | +2, +11, -20 |
| Without the 10 best days (Sharpe) | 0.97 | -0.79 |
| Correlation with the Flow Book, daily | 0.28 | 0.29 |
| Flow Book's 20 worst days, mean | -0.28% | -0.50% |
| Mean month when alts rose / fell | +2.7% / +2.3% | +0.3% / -0.5% |
| 50/50 risk mix, against the Flow Book alone (Sharpe) | 1.89 against 1.66 | 0.87 against 1.48 |

Fails 4 of 5 items (only "2 of 3 years up" passes). Parts in the sealed window: spot buying 0.37, residual momentum 0.23,
skew -0.99; none above 0 at 2x costs. That window is now spent for these three facts as daily ranks.

Design controls: no lookahead on 5 random dates (gap 0); 100 random-score books had a 95th percentile of 0.45 and one beat
the blend (1.65) (`out/blend_random.txt`). Design t 2.8 against about 1.9 expected from the best of 20 versions. Two
warnings were in the freeze and proved right: 2023 was already negative, and without its ten best coins the Sharpe was -0.04.
The signs came from the map of 58 facts, so the true search was wider than 20.
Do not quote the "swapped coins" line in `out/blend_checks.txt`: those books held 39 names against 70.

## 3. Trend sleeve on majors: design only, not validated (`trend.py`, `trend_checks.py`, `mix.py`)
Signal: average sign of the return over three lookbacks (7/14/28 or 28/60/120 days). Sized to 20% yearly volatility, at most 1x gross.
Coins: BTC+ETH, top 10 or top 30. Twelve versions, all between Sharpe 0.88 and 1.31. Below is the **average of all six
long/flat cells**, so none was picked.

| Design 2020-09 to 2023-12 | Trend, long/flat | Trend, long/short | Always long, same sizing |
|---|---|---|---|
| Sharpe, 1x / 2x | 1.27 / 1.21 | 1.15 / 1.05 | 0.49 to 0.83 |
| Return a year, max drawdown | +13.6%, 13.4% | +14.0%, 15.3% | +10 to +20%, 36 to 38% |
| By year | +12, +23, -9, +19 | +11, +19, +5, +12 | 2022: -32 to -34 |
| Correlation with the Flow Book | -0.21 | -0.07 | -0.17 to -0.29 |
| Flow Book's 20 worst days, mean | +0.60% | +0.44% | +0.79 to +1.04% |
| Mean month when alts rose / fell | +3.2% / -1.1% | +1.9% / +0.3% | +5.5 to +6.3% / -3.5 to -4.2% |

- Mix, equal trailing risk (`out/mix_design.csv`): Flow Book alone Sharpe 1.66, drawdown 10.0%. With trend long/flat **2.20, 6.4%**
  (1.87 at 2x costs). With long/short 2.08, 6.3%.
- Timing control: the same weights shifted in time have a median Sharpe of 0.61 and a 95th percentile of 1.16; the real one beats 98%.
- Older years, not used to choose anything (BTC+ETH spot, 2018-01 to 2020-08, both lookback sets): long/flat Sharpe 1.23 and 1.37,
  drawdown 13 to 16%, against 0.44 and 44.5% for always long.
- **The case against:** Table C says the daily trend family has read every year to 2026-11, so there was no sealed look here. The
  ledger's record after 2024 is poor: Donchian v1 made -0.192R a trade on 2025-01 to 2026-10, and v1 and v3 failed. Expect
  well under the design figure. Design t is 2.3, and 2020-23 held a large bull market.

## 4. Against Rassam's 1R target
None of these are stop-based trades, so there is no R a trade to report. A daily ranked book cannot meet that target as worded.

## 5. Versions
20 design versions (12 trend, 8 blends), plus 15 check rows and the 6 rows of the one sealed read, all in `versions.csv`.
Two exceptions to "chosen on odd quarters": the maps and blends were read with odd and even side by side.

## 6. Not tested
- Book depth: archive starts in 2023, one design year (the web lab agrees). CTREND: not built, the web lab found a re-audit at Sharpe 0.01.
- Bybit as a second venue for these facts, dated-futures basis, listing age as its own rank route (round 11's dilution book failed).
- Positioning has only about two design years, and top-trader ratios are missing for most of 2022.
- No blind rebuild by a second reader. Orders are filled at the daily open with fixed slippage; market impact is not modelled.

## 7. One suggestion to the lead
Put the trend sleeve on paper beside the Flow Book: average of the six long/flat cells, own ledger, equal risk. Freeze the rule and
its stop rule first, and label it unpassed. It covers the Flow Book's known gap, flat when alts rise. Do not wire the blend.
This is a new paper route, so it needs Rassam's yes.
