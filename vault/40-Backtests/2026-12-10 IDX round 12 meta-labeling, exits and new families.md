---
type: backtest
date: 2026-12-10
market: idx
status: done
verdict: no version passed its pre-registered rule
tags: [backtest, idx, round-12, meta-labeling, exits]
source: claude
updated: 2026-12-10
---

# IDX round 12: meta-labeling, managed exits and two new families (2026-12-10)

Tables for [[2026-12-10 IDX strategies round 12]]. Rules fixed before any result: `scripts/research/idx_round12/PREREG.md`. Bars: Yahoo daily, 2009-01-01 to 2026-11-27, today's All IDX listing (838 stocks, 830 with bars), the real engine, IDX fees 0.15% buy and 0.25% sell, 10 bps slippage a side, 100-share lots. Every number below is read from `data/results/research/idx_round12/*.json` by `scripts/research/idx_round12/report.py`.

## 1. Meta-labeling walk-forward (pass rule P1-P7)

Samples: 5490 plain trades of the six strategies (closed by the end of data); out-of-sample (signals 2013-2026): 4436; share of winners 0.352. One run.

| Test year | Training trades | Test trades | Penalty chosen | Threshold |
|---|---|---|---|---|
| 2013 | 1003 | 197 | 1000 | 0.3571 |
| 2014 | 1239 | 302 | 1000 | 0.3895 |
| 2015 | 1515 | 72 | 1000 | 0.3654 |
| 2016 | 1622 | 203 | 1000 | 0.3767 |
| 2017 | 1809 | 246 | 1000 | 0.3683 |
| 2018 | 2056 | 159 | 1000 | 0.3812 |
| 2019 | 2211 | 218 | 100 | 0.3712 |
| 2020 | 2436 | 172 | 100 | 0.3627 |
| 2021 | 2512 | 582 | 100 | 0.3609 |
| 2022 | 3077 | 387 | 100 | 0.3621 |
| 2023 | 3569 | 201 | 100 | 0.3587 |
| 2024 | 3785 | 324 | 100 | 0.3549 |
| 2025 | 4100 | 875 | 1000 | 0.366 |
| 2026 | 4770 | 498 | 100 | 0.3497 |

| Set | Trades | Win % | Break-even win % | Avg R | Total R | PF |
|---|---|---|---|---|---|---|
| All out-of-sample trades | 4436 | 35.2 | 21.0 | +0.535 | +2371 | 2.05 |
| Taken by the model (62.4%) | 2770 | 39.0 | 22.6 | +0.600 | +1663 | 2.19 |

Expectancy difference, month-block bootstrap (2,000): 5th percentile -0.0177R, median +0.0642R, 95th +0.1468R. Brier 0.22651 against 0.22932 for the training base rate.

| Period | All: trades, win %, avg R | Taken: trades, win %, avg R | Difference |
|---|---|---|---|
| 2013-2017 | 1020, 37.7, +0.327 | 949, 38.8, +0.328 | +0.002 |
| 2018-2021 | 1131, 37.8, +0.725 | 575, 43.7, +0.869 | +0.144 |
| 2022-2026 | 2285, 32.8, +0.533 | 1246, 37.0, +0.684 | +0.151 |

| Strategy | All: trades/yr, win % (BE), avg R, demo % (DD) | Taken: trades/yr, win % (BE), avg R, demo % (DD) | Gates all / taken |
|---|---|---|---|
| 52w v10 | 56.2, 38.6 (23.2), +0.573, 568.46 (-13.6) | 39.3, 40.7 (24.2), +0.577, 427.49 (-14.4) | True / True |
| 52w Alt v4 | 47.3, 37.0 (20.4), +0.785, 440.35 (-14.3) | 33.4, 38.5 (20.7), +0.817, 525.57 (-14.2) | False / False |
| Calm v5 | 51.6, 26.5 (13.8), +0.452, 823.6 (-13.2) | 19.9, 32.0 (19.1), +0.361, 145.99 (-7.5) | True / True |
| Elliott W3 v11 | 44.1, 31.0 (15.6), +0.771, 1517.66 (-10.8) | 20.4, 37.2 (15.9), +1.121, 990.68 (-6.1) | True / True |
| Squeeze | 41.4, 37.7 (25.7), +0.380, 125.07 (-10.5) | 28.3, 41.5 (24.6), +0.547, 130.41 (-11.6) | True / True |
| Turtle | 81.9, 38.4 (26.8), +0.366, 108.58 (-11.4) | 60.1, 39.9 (26.7), +0.421, 114.4 (-13.8) | False / True |

Keep-share curve (shown, never chosen from):

| Keep | Share | Trades | Win % | Avg R | Total R |
|---|---|---|---|---|---|
| 0.4 | 0.456 | 2024 | 39.6 | +0.567 | +1147 |
| 0.5 | 0.546 | 2424 | 39.4 | +0.595 | +1442 |
| 0.6 | 0.624 | 2770 | 39.0 | +0.600 | +1663 |
| 0.7 | 0.706 | 3131 | 38.2 | +0.565 | +1769 |
| 0.8 | 0.787 | 3490 | 37.4 | +0.575 | +2007 |
| 0.9 | 0.889 | 3942 | 36.6 | +0.554 | +2186 |
| 1.0 | 1.0 | 4436 | 35.2 | +0.535 | +2371 |

Calibration (deciles of p): 0.243 -> 0.223; 0.301 -> 0.300; 0.335 -> 0.311; 0.360 -> 0.323; 0.378 -> 0.394; 0.393 -> 0.393; 0.407 -> 0.410; 0.422 -> 0.366; 0.441 -> 0.446; 0.493 -> 0.358

| Rule | Result |
|---|---|
| P1 | FAIL |
| P2 | pass |
| P3 | pass |
| P4 | FAIL |
| P5 | pass |
| P6 | pass |
| P7 | pass |

**Verdict: fail.** No model file is written (`config/metalabel/idx.json` absent), nothing wired.

## 2. Managed exits, design set (entries 2018-2026), round 6 selection rule

No version was kept, so no holdout look was taken.

#### idx-52w-high-hold-v10
| Version | Trades | a year | Win % | Break-even win % | Avg R | PF | Demo % | Demo DD % | Trades >= +10% (%) | Stock-resampled p05 R | Without top 5% stocks R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| X0 plain | 602 | 68.9 | 37.0 | 21.2 | +0.634 | 2.19 | 458.64 | -13.6 | 24.4 | +0.413 | +0.203 |
| X1 1/3 off at +1R, BE at +1R | 607 | 69.4 | 54.2 | 38.7 | +0.384 | 1.87 | 225.74 | -8.6 | 21.6 | +0.253 | +0.112 | demo below parent; expectancy below parent - 0.05R |
| X2 1/2 off at +2R, BE at +1R | 607 | 69.4 | 51.6 | 37.3 | +0.357 | 1.79 | 201.28 | -8.6 | 30.0 | +0.243 | +0.131 | demo below parent; expectancy below parent - 0.05R |
| X3 SL+ ladder 2>1, 3>2, 5>3.5R | 605 | 69.2 | 41.7 | 28.3 | +0.417 | 1.81 | 239.45 | -17.2 | 30.7 | +0.260 | +0.126 | demo below parent; expectancy below parent - 0.05R |
| X4 early TP: RSI>80 at +2R | 605 | 69.2 | 37.7 | 27.5 | +0.315 | 1.59 | 202.05 | -14.4 | 28.4 | +0.194 | +0.145 | demo below parent; expectancy below parent - 0.05R |
| X5 soft time stop 20 | 620 | 70.9 | 45.8 | 31.9 | +0.394 | 1.8 | 368.22 | -15.8 | 24.8 | +0.245 | +0.103 | demo below parent; expectancy below parent - 0.05R |
| X6 15% take-profit | 611 | 69.9 | 53.0 | 46.4 | +0.133 | 1.3 | 65.57 | -18.2 | 50.6 | +0.062 | +0.044 | demo below parent; expectancy below parent - 0.05R |

#### idx-52w-high-hold-alt-v4
| Version | Trades | a year | Win % | Break-even win % | Avg R | PF | Demo % | Demo DD % | Trades >= +10% (%) | Stock-resampled p05 R | Without top 5% stocks R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| X0 plain | 482 | 55.1 | 36.5 | 18.1 | +0.984 | 2.61 | 381.4 | -14.3 | 25.1 | +0.582 | +0.251 |
| X1 1/3 off at +1R, BE at +1R | 489 | 55.9 | 53.2 | 34.5 | +0.558 | 2.16 | 171.32 | -12.2 | 19.0 | +0.277 | +0.069 | demo below parent; expectancy below parent - 0.05R |
| X2 1/2 off at +2R, BE at +1R | 489 | 55.9 | 51.1 | 34.8 | +0.475 | 1.96 | 149.13 | -12.6 | 27.8 | +0.245 | +0.084 | demo below parent; expectancy below parent - 0.05R |
| X3 SL+ ladder 2>1, 3>2, 5>3.5R | 485 | 55.5 | 42.3 | 29.5 | +0.436 | 1.75 | 247.74 | -13.2 | 30.3 | +0.247 | +0.089 | demo below parent; expectancy below parent - 0.05R |
| X4 early TP: RSI>80 at +2R | 484 | 55.3 | 37.8 | 28.7 | +0.310 | 1.51 | 84.41 | -10.6 | 31.0 | +0.162 | +0.123 | demo below parent; expectancy below parent - 0.05R |
| X5 soft time stop 20 | 499 | 57.1 | 47.3 | 32.2 | +0.469 | 1.89 | 251.17 | -13.5 | 25.7 | +0.284 | +0.127 | demo below parent; expectancy below parent - 0.05R |
| X6 15% take-profit | 495 | 56.6 | 49.1 | 45.0 | +0.093 | 1.18 | 24.12 | -14.6 | 47.1 | -0.000 | -0.011 | demo below parent; expectancy below parent - 0.05R; fails the clustered tests the parent passes |

#### idx-calm-uptrend-v5
| Version | Trades | a year | Win % | Break-even win % | Avg R | PF | Demo % | Demo DD % | Trades >= +10% (%) | Stock-resampled p05 R | Without top 5% stocks R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| X0 plain | 512 | 57.7 | 24.8 | 11.4 | +0.562 | 2.56 | 567.56 | -13.2 | 13.5 | +0.243 | +0.002 |
| X1 1/3 off at +1R, BE at +1R | 520 | 58.6 | 37.3 | 23.1 | +0.304 | 1.98 | 208.15 | -12.3 | 12.3 | +0.112 | -0.011 | demo below parent; expectancy below parent - 0.05R; fails the clustered tests the parent passes |
| X2 1/2 off at +2R, BE at +1R | 520 | 58.6 | 36.5 | 23.8 | +0.265 | 1.85 | 173.11 | -13.1 | 18.1 | +0.110 | +0.008 | demo below parent; expectancy below parent - 0.05R |
| X3 SL+ ladder 2>1, 3>2, 5>3.5R | 529 | 59.7 | 28.4 | 16.8 | +0.331 | 1.96 | 221.11 | -12.3 | 18.0 | +0.103 | +0.017 | demo below parent; expectancy below parent - 0.05R |
| X4 early TP: RSI>80 at +2R | 526 | 59.3 | 25.9 | 18.6 | +0.189 | 1.53 | 130.58 | -16.8 | 16.3 | +0.072 | -0.010 | demo below parent; expectancy below parent - 0.05R; fails the clustered tests the parent passes |
| X5 soft time stop 20 | 558 | 62.9 | 33.0 | 21.5 | +0.271 | 1.79 | 242.39 | -13.3 | 16.3 | +0.069 | -0.016 | demo below parent; expectancy below parent - 0.05R; fails the clustered tests the parent passes |
| X6 15% take-profit | 545 | 61.5 | 33.9 | 29.1 | +0.082 | 1.25 | 42.27 | -13.7 | 31.7 | +0.020 | -0.010 | demo below parent; expectancy below parent - 0.05R; fails the clustered tests the parent passes |

#### idx-elliott-wave3-swing-v11
| Version | Trades | a year | Win % | Break-even win % | Avg R | PF | Demo % | Demo DD % | Trades >= +10% (%) | Stock-resampled p05 R | Without top 5% stocks R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| X0 plain | 498 | 56.0 | 29.7 | 14.9 | +0.757 | 2.42 | 692.04 | -10.8 | 20.9 | +0.428 | +0.085 |
| X1 1/3 off at +1R, BE at +1R | 505 | 56.8 | 46.3 | 31.1 | +0.387 | 1.91 | 137.77 | -13.6 | 19.2 | +0.209 | +0.024 | demo below parent; expectancy below parent - 0.05R |
| X2 1/2 off at +2R, BE at +1R | 505 | 56.8 | 45.0 | 30.8 | +0.360 | 1.84 | 138.43 | -12.0 | 26.9 | +0.205 | +0.060 | demo below parent; expectancy below parent - 0.05R |
| X3 SL+ ladder 2>1, 3>2, 5>3.5R | 514 | 57.8 | 34.8 | 23.4 | +0.386 | 1.75 | 128.7 | -15.3 | 28.0 | +0.194 | +0.011 | demo below parent; expectancy below parent - 0.05R |
| X4 early TP: RSI>80 at +2R | 508 | 57.1 | 31.5 | 21.2 | +0.376 | 1.71 | 118.0 | -13.6 | 26.4 | +0.204 | +0.077 | demo below parent; expectancy below parent - 0.05R |
| X5 soft time stop 20 | 538 | 60.5 | 41.4 | 26.6 | +0.447 | 1.96 | 363.01 | -13.2 | 24.5 | +0.215 | +0.046 | demo below parent; expectancy below parent - 0.05R |
| X6 15% take-profit | 538 | 60.5 | 46.1 | 41.0 | +0.099 | 1.23 | 39.67 | -14.7 | 45.0 | +0.021 | -0.013 | demo below parent; expectancy below parent - 0.05R; fails the clustered tests the parent passes |

#### idx-near-high-squeeze-release-momentum
| Version | Trades | a year | Win % | Break-even win % | Avg R | PF | Demo % | Demo DD % | Trades >= +10% (%) | Stock-resampled p05 R | Without top 5% stocks R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| X0 plain | 463 | 53.2 | 38.2 | 25.6 | +0.413 | 1.8 | 99.51 | -10.5 | 24.6 | +0.222 | +0.074 |
| X1 1/3 off at +1R, BE at +1R | 467 | 53.7 | 53.1 | 39.9 | +0.304 | 1.7 | 68.93 | -8.4 | 22.9 | +0.170 | +0.066 | demo below parent; expectancy below parent - 0.05R |
| X2 1/2 off at +2R, BE at +1R | 467 | 53.7 | 50.7 | 38.1 | +0.293 | 1.67 | 64.16 | -9.2 | 27.2 | +0.165 | +0.081 | demo below parent; expectancy below parent - 0.05R |
| X3 SL+ ladder 2>1, 3>2, 5>3.5R | 465 | 53.4 | 38.9 | 30.8 | +0.222 | 1.43 | 41.46 | -10.2 | 28.2 | +0.094 | +0.007 | demo below parent; expectancy below parent - 0.05R |
| X4 early TP: RSI>80 at +2R | 464 | 53.3 | 38.4 | 27.6 | +0.325 | 1.63 | 121.55 | -9.7 | 27.8 | +0.180 | +0.117 | expectancy below parent - 0.05R |
| X5 soft time stop 20 | 485 | 55.7 | 48.7 | 36.8 | +0.284 | 1.63 | 142.58 | -8.1 | 22.5 | +0.147 | +0.030 | expectancy below parent - 0.05R |
| X6 15% take-profit | 487 | 56.0 | 50.5 | 46.0 | +0.091 | 1.2 | 43.48 | -12.6 | 47.2 | +0.003 | -0.015 | demo below parent; expectancy below parent - 0.05R; fails the clustered tests the parent passes |

#### idx-turtle-breakout-sweep
| Version | Trades | a year | Win % | Break-even win % | Avg R | PF | Demo % | Demo DD % | Trades >= +10% (%) | Stock-resampled p05 R | Without top 5% stocks R |
|---|---|---|---|---|---|---|---|---|---|---|---|
| X0 plain | 867 | 99.6 | 38.4 | 26.4 | +0.394 | 1.74 | 90.25 | -11.2 | 24.9 | +0.253 | +0.095 |
| X1 1/3 off at +1R, BE at +1R | 876 | 100.6 | 51.5 | 39.5 | +0.289 | 1.62 | 57.28 | -18.2 | 22.7 | +0.169 | +0.024 | demo below parent; expectancy below parent - 0.05R |
| X2 1/2 off at +2R, BE at +1R | 876 | 100.6 | 49.2 | 37.9 | +0.280 | 1.59 | 54.64 | -18.8 | 29.6 | +0.172 | +0.055 | demo below parent; expectancy below parent - 0.05R |
| X3 SL+ ladder 2>1, 3>2, 5>3.5R | 878 | 100.8 | 39.9 | 28.9 | +0.336 | 1.63 | 123.75 | -10.0 | 31.2 | +0.219 | +0.099 | expectancy below parent - 0.05R |
| X4 early TP: RSI>80 at +2R | 910 | 104.5 | 39.2 | 29.6 | +0.285 | 1.54 | 73.92 | -13.2 | 28.7 | +0.184 | +0.112 | demo below parent; expectancy below parent - 0.05R |
| X5 soft time stop 20 | 932 | 107.0 | 47.1 | 36.8 | +0.250 | 1.53 | 112.21 | -9.2 | 23.2 | +0.151 | +0.047 | expectancy below parent - 0.05R |
| X6 15% take-profit | 1131 | 129.9 | 50.8 | 45.5 | +0.108 | 1.24 | 48.03 | -12.3 | 49.3 | +0.049 | -0.002 | demo below parent; expectancy below parent - 0.05R; fails the clustered tests the parent passes |

## 3. One IDX tick of slippage a side instead of 10 bps (plain versions)

| Strategy, entries | Trades | 10 bps: avg R, win %, PF, demo %, gates | 1 tick: avg R, win %, PF, demo %, pooled DD %, gates | Median tick |
|---|---|---|---|---|
| 52w-high-hold-v10 2018-2026 | 601 | +0.632, 36.9, 2.18, 458.64, True | +0.549, 35.9, 1.94, 348.19, 19.0, True | 54.3 bps |
| 52w-high-hold-v10 2009-2026 | 966 | +0.516, 38.5, 1.96, 739.88, True | +0.421, 36.6, 1.71, 456.99, 26.8, False | 53.1 bps |
| 52w-high-hold-v10 2018-2026 >= Rp 1 bn | 480 | +0.570, 39.8, 2.14, 238.25, True | +0.490, 39.0, 1.89, 179.1, 17.3, True | 49.7 bps |
| 52w-high-hold-alt-v4 2018-2026 | 481 | +0.982, 36.4, 2.6, 381.4, True | +0.894, 36.0, 2.34, 300.3, 21.4, True | 48.5 bps |
| 52w-high-hold-alt-v4 2009-2026 | 803 | +0.667, 36.5, 2.08, 518.42, False | +0.569, 35.5, 1.84, 338.93, 37.4, False | 49.4 bps |
| 52w-high-hold-alt-v4 2018-2026 >= Rp 1 bn | 406 | +0.850, 38.4, 2.46, 267.1, True | +0.766, 37.9, 2.21, 211.77, 23.9, True | 46.5 bps |
| calm-uptrend-v5 2018-2026 | 511 | +0.563, 24.9, 2.56, 567.94, True | +0.476, 22.9, 2.12, 433.07, 19.8, True | 53.1 bps |
| calm-uptrend-v5 2009-2026 | 889 | +0.528, 28.1, 2.46, 1453.81, True | +0.436, 25.9, 2.03, 948.16, 19.8, True | 51.1 bps |
| calm-uptrend-v5 2018-2026 >= Rp 1 bn | 466 | +0.547, 24.7, 2.52, 436.82, True | +0.465, 22.5, 2.11, 337.49, 18.2, True | 51.2 bps |
| elliott-wave3-swing-v11 2018-2026 | 495 | +0.749, 29.5, 2.39, 692.52, True | +0.660, 28.1, 2.1, 584.51, 18.1, True | 57.4 bps |
| elliott-wave3-swing-v11 2009-2026 | 728 | +0.729, 32.1, 2.39, 1950.04, True | +0.634, 30.6, 2.08, 1439.15, 18.1, True | 56.8 bps |
| elliott-wave3-swing-v11 2018-2026 >= Rp 1 bn | 397 | +0.700, 30.0, 2.34, 390.2, True | +0.612, 28.2, 2.05, 326.8, 20.8, True | 53.5 bps |
| near-high-squeeze-release-momentum 2018-2026 | 462 | +0.409, 38.1, 1.79, 99.51, True | +0.318, 32.9, 1.55, 76.37, 24.6, True | 61.2 bps |
| near-high-squeeze-release-momentum 2009-2026 | 682 | +0.468, 40.2, 1.96, 233.81, True | +0.369, 35.5, 1.67, 164.62, 23.5, True | 56.9 bps |
| near-high-squeeze-release-momentum 2018-2026 >= Rp 1 bn | 352 | +0.414, 38.1, 1.83, 117.16, True | +0.328, 33.5, 1.59, 93.72, 20.3, True | 54.6 bps |
| turtle-breakout-sweep 2018-2026 | 866 | +0.392, 38.3, 1.73, 90.25, False | +0.301, 32.6, 1.51, 68.45, 33.4, False | 57.1 bps |
| turtle-breakout-sweep 2009-2026 | 1422 | +0.416, 41.1, 1.84, 166.59, False | +0.316, 35.7, 1.57, 101.0, 34.1, False | 54.9 bps |
| turtle-breakout-sweep 2018-2026 >= Rp 1 bn | 638 | +0.472, 39.8, 1.91, 92.49, True | +0.388, 34.8, 1.68, 72.68, 24.9, True | 51.9 bps |

Gates here: 100 trades, PF 1.3, +0.15R, the 1%-a-trade pooled drawdown within 25%, positive at 2x costs, Monte Carlo DD95 within 35% (no OOS/IS split: these are whole windows).

## 4. N1: weekly cross-sectional book ranked by a learned score (2012-2026, one run)

| Book | CAGR % | Benchmark CAGR % | Sharpe | Max DD % | Excess 2012-2018 | Excess 2019-2026 | Trades | Trade win % | Avg trade % | Weeks in cash | Pass |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 | 11.89 | 6.69 | 0.8 | 34.8 | 5.89 | 4.59 | 758 | 45.4 | 2.25 | 0 | False |
| B2 | 8.93 | 6.69 | 0.86 | 19.5 | 5.29 | -0.38 | 948 | 42.8 | 1.45 | 301 | False |

B1 by year (%): 2012 19.5, 2013 15.1, 2014 14.3, 2015 -3.4, 2016 10.9, 2017 39.3, 2018 -7.9, 2019 4.2, 2020 -8.2, 2021 16.5, 2022 12.4, 2023 9.3, 2024 17.6, 2025 35.3, 2026 10.6

B2 by year (%): 2012 24.1, 2013 33.4, 2014 12.6, 2015 -3.2, 2016 5.5, 2017 24.2, 2018 -11.9, 2019 7.4, 2020 12.6, 2021 14.6, 2022 -13.7, 2023 -0.1, 2024 14.8, 2025 15.4, 2026 6.7

## 5. N2: drift after the earnings-announcement return (idx.id filing dates)

Design events (d1 2019-07-01 to 2023-12-31, Rp 1 bn a day): 3716; EAR quantiles {'0.5': -0.0034, '0.8': 0.0305, '0.9': 0.0585, '0.95': 0.0929}; median days from filing to d1 1.0.

| Cell (EAR / hold) | Trades | a year | Win % (BE) | Avg R | Avg R, 1 tick | PF | Avg % | Demo % (DD) | Control avg % | Pass |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.03/20 | 723 | 163.6 | 41.9 (41.5) | +0.007 | -0.066 | 1.02 | -0.01 | 6.78 (-15.6) | 0.22 | False |
| 0.03/40 | 713 | 161.4 | 41.5 (37.2) | +0.100 | +0.026 | 1.2 | 0.65 | -4.59 (-14.9) | -0.21 | False |
| 0.03/60 | 690 | 156.1 | 37.8 (31.6) | +0.175 | +0.102 | 1.32 | 2.28 | 2.88 (-17.0) | 0.62 | True |
| 0.05/20 | 459 | 103.9 | 41.2 (40.0) | +0.019 | -0.050 | 1.05 | -0.03 | -16.9 (-22.5) | 0.19 | False |
| 0.05/40 | 455 | 103.0 | 40.0 (38.6) | +0.032 | -0.037 | 1.06 | -0.45 | -2.59 (-11.5) | -0.07 | False |
| 0.05/60 | 446 | 100.9 | 37.4 (33.5) | +0.107 | +0.038 | 1.19 | 1.12 | -3.94 (-9.4) | 0.92 | False |
| 0.08/20 | 227 | 52.0 | 41.9 (37.0) | +0.088 | +0.024 | 1.22 | 0.78 | 8.04 (-12.7) | 0.17 | False |
| 0.08/40 | 226 | 51.8 | 43.8 (39.7) | +0.089 | +0.026 | 1.18 | -0.36 | -6.35 (-11.7) | -0.06 | False |
| 0.08/60 | 224 | 51.4 | 39.3 (34.0) | +0.137 | +0.074 | 1.26 | 0.22 | -5.47 (-12.3) | 1.03 | False |

Best design cell: 0.03/60.

Holdout (2024-01-01 to 2026-11-27), one look at 0.03/60: 535 trades, win 31.0% (break-even 26.8%), +0.148R (+0.081R with 1 tick), PF 1.23, demo 19.02%; control avg 0.25%. Pass: False.

## 6. Trade anatomy of the six plain strategies (descriptive)

Trades: 5490 (plain versions, closed by 2026-11-27), signals 2010-02-02 to 2026-10-22.


### Per strategy

| Strategy | Trades | a year | Win % | Break-even win % | Avg R | Avg win R | Avg loss R | Winners: median bars | Losers: median bars | Losers that first reached +1R | Winners' median worst dip (R) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 52w Alt v4 | 803 | 48 | 36.5 | 21.6 | +0.667 | +3.51 | -0.97 | 61 | 12 | 27% | -0.45 |
| 52w v10 | 966 | 58 | 38.5 | 24.2 | +0.516 | +2.73 | -0.87 | 44 | 10 | 27% | -0.42 |
| Calm v5 | 889 | 53 | 28.1 | 13.7 | +0.528 | +3.16 | -0.50 | 51 | 8 | 16% | -0.27 |
| Elliott W3 v11 | 728 | 44 | 32.1 | 16.6 | +0.729 | +3.90 | -0.77 | 63 | 10 | 25% | -0.36 |
| Squeeze | 682 | 41 | 40.2 | 25.5 | +0.468 | +2.38 | -0.81 | 40 | 13 | 24% | -0.35 |
| Turtle | 1422 | 85 | 41.1 | 27.5 | +0.416 | +2.21 | -0.84 | 39 | 12 | 24% | -0.34 |
| **All six** | 5490 | 328 | 36.6 | 21.8 | +0.536 | +2.83 | -0.79 | 47 | 11 | 24% | -0.37 |

### By signal years

| Group | Trades | Win % | Break-even win % | Avg R | Total R |
|---|---|---|---|---|---|
| 2009-2014 | 1553 | 40.6 | 26.4 | +0.437 | +679 |
| 2015-2017 | 521 | 38.4 | 23.8 | +0.435 | +227 |
| 2018-2021 | 1131 | 37.8 | 19.2 | +0.725 | +820 |
| 2022-2026 | 2285 | 32.8 | 19.8 | +0.533 | +1218 |

### Breadth (share of stocks above their 50-day average) at the signal

| Group | Trades | Win % | Break-even win % | Avg R | Total R |
|---|---|---|---|---|---|
| < 35% | 437 | 27.9 | 16.0 | +0.551 | +241 |
| 35-50% | 1045 | 33.3 | 19.3 | +0.534 | +558 |
| 50-65% | 2169 | 38.7 | 22.0 | +0.603 | +1308 |
| >= 65% | 1515 | 37.6 | 24.9 | +0.427 | +646 |
| no reading | 324 | 39.8 | 22.7 | +0.588 | +190 |

### IHSG trend

| Group | Trades | Win % | Break-even win % | Avg R | Total R |
|---|---|---|---|---|---|
| IHSG above its 200-day | 4748 | 37.3 | 21.7 | +0.569 | +2701 |
| IHSG below its 200-day | 742 | 31.9 | 22.4 | +0.327 | +242 |

### Sector (today's IDX-IC sector)

| Group | Trades | Win % | Break-even win % | Avg R | Total R |
|---|---|---|---|---|---|
| Basic Materials | 663 | 36.0 | 25.3 | +0.340 | +225 |
| Consumer Cyclicals | 676 | 34.0 | 19.3 | +0.593 | +401 |
| Consumer Non-Cyclicals | 799 | 37.0 | 19.4 | +0.744 | +594 |
| Energy | 805 | 38.4 | 19.5 | +0.765 | +616 |
| Financials | 717 | 36.3 | 30.1 | +0.159 | +114 |
| Healthcare | 238 | 41.6 | 22.8 | +0.655 | +156 |
| Industrials | 313 | 30.7 | 24.3 | +0.195 | +61 |
| Infrastructures | 401 | 42.1 | 24.5 | +0.563 | +226 |
| Properties & Real Estate | 512 | 34.8 | 23.8 | +0.372 | +191 |
| Technology | 176 | 35.8 | 11.9 | +1.418 | +250 |
| Transportation & Logistics | 188 | 36.7 | 21.4 | +0.603 | +113 |
| Unclassified | 2 | 0.0 | None | -1.061 | -2 |

### Sector strength rank at the signal (126-session return of its liquid members)

| Group | Trades | Win % | Break-even win % | Avg R | Total R |
|---|---|---|---|---|---|
| top fifth | 1675 | 37.9 | 19.2 | +0.766 | +1283 |
| upper middle | 1754 | 39.0 | 21.7 | +0.620 | +1088 |
| lower middle | 1328 | 33.0 | 24.6 | +0.275 | +366 |
| bottom fifth | 692 | 33.4 | 24.8 | +0.275 | +190 |
| no rank | 41 | 48.8 | 31.6 | +0.428 | +18 |

### Traded value (20-session median) at the signal

| Group | Trades | Win % | Break-even win % | Avg R | Total R |
|---|---|---|---|---|---|
| < Rp 1 bn | 1010 | 32.4 | 18.8 | +0.630 | +637 |
| Rp 1-5 bn | 1587 | 37.1 | 19.9 | +0.674 | +1070 |
| Rp 5-20 bn | 1401 | 37.8 | 21.9 | +0.564 | +790 |
| >= Rp 20 bn | 1492 | 37.7 | 27.0 | +0.300 | +448 |

### Relative volume on the signal bar

| Group | Trades | Win % | Break-even win % | Avg R | Total R |
|---|---|---|---|---|---|
| < 0.8x | 618 | 32.5 | 14.8 | +0.711 | +440 |
| 0.8-1.5x | 918 | 34.0 | 23.0 | +0.339 | +311 |
| 1.5-3x | 1691 | 38.6 | 23.7 | +0.506 | +855 |
| >= 3x | 2263 | 37.2 | 22.2 | +0.591 | +1338 |

### Distance below the 250-session closing high

| Group | Trades | Win % | Break-even win % | Avg R | Total R |
|---|---|---|---|---|---|
| > 15% below | 496 | 23.4 | 13.7 | +0.393 | +195 |
| 5-15% below | 881 | 33.7 | 18.0 | +0.548 | +482 |
| 0-5% below | 805 | 37.5 | 22.6 | +0.481 | +387 |
| at the high | 3308 | 39.1 | 23.9 | +0.568 | +1879 |

### ATR(14) as % of price

| Group | Trades | Win % | Break-even win % | Avg R | Total R |
|---|---|---|---|---|---|
| < 2% | 346 | 35.0 | 22.0 | +0.548 | +190 |
| 2-3% | 1323 | 38.7 | 26.7 | +0.363 | +481 |
| 3-4.5% | 2019 | 39.6 | 20.7 | +0.698 | +1410 |
| >= 4.5% | 1802 | 31.9 | 19.7 | +0.479 | +863 |

### 12-month return

| Group | Trades | Win % | Break-even win % | Avg R | Total R |
|---|---|---|---|---|---|
| < 0% | 64 | 26.6 | 25.5 | +0.034 | +2 |
| 0-30% | 576 | 34.4 | 26.1 | +0.288 | +166 |
| 30-100% | 2595 | 36.7 | 24.4 | +0.393 | +1021 |
| >= 100% | 2254 | 37.3 | 18.5 | +0.779 | +1756 |

### RSI(14)

| Group | Trades | Win % | Break-even win % | Avg R | Total R |
|---|---|---|---|---|---|
| < 50 | 31 | 12.9 | 12.1 | +0.026 | +1 |
| 50-60 | 999 | 29.3 | 15.4 | +0.457 | +456 |
| 60-70 | 1728 | 38.9 | 23.4 | +0.551 | +952 |
| >= 70 | 2732 | 38.0 | 23.3 | +0.562 | +1535 |

### The scan's six chart confirmations at the signal bar

| Confirmation | With: trades | win % | avg R | Without: trades | win % | avg R |
|---|---|---|---|---|---|---|
| trend | 5044 | 37.5 | +0.546 | 446 | 25.8 | +0.427 |
| structure | 1694 | 39.0 | +0.449 | 3796 | 35.5 | +0.575 |
| volume | 4160 | 37.8 | +0.544 | 1330 | 32.8 | +0.510 |
| level | 3039 | 34.4 | +0.451 | 2451 | 39.3 | +0.641 |
| relative strength | 4733 | 36.7 | +0.539 | 757 | 36.1 | +0.519 |
| volatility | 4499 | 36.2 | +0.542 | 991 | 38.1 | +0.511 |

### Number of chart confirmations (of 6)

| Group | Trades | Win % | Break-even win % | Avg R | Total R |
|---|---|---|---|---|---|
| 0 | 4 | 50.0 | 13.0 | +1.087 | +4 |
| 1 | 50 | 32.0 | 10.3 | +1.019 | +51 |
| 2 | 294 | 33.0 | 18.0 | +0.500 | +147 |
| 3 | 870 | 34.7 | 18.6 | +0.594 | +517 |
| 4 | 1933 | 37.6 | 22.1 | +0.554 | +1070 |
| 5-6 | 2339 | 36.9 | 23.5 | +0.494 | +1154 |

### Exit reason

| Group | Trades | Win % | Break-even win % | Avg R | Total R |
|---|---|---|---|---|---|
| exit_rule | 3063 | 44.1 | 17.4 | +0.786 | +2408 |
| soft_time_stop | 64 | 100.0 | None | +8.925 | +571 |
| stop | 1543 | 4.7 | 97.5 | -0.998 | -1539 |
| stop_gap | 274 | 0.0 | None | -1.180 | -323 |
| time_stop | 546 | 95.1 | 7.1 | +3.347 | +1828 |

### Best price reached while open (MFE)

| Group | Trades | Win % | Break-even win % | Avg R | Total R |
|---|---|---|---|---|---|
| < 0.5R | 1883 | 1.1 | 81.2 | -0.858 | -1615 |
| 0.5-1R | 831 | 4.7 | 72.8 | -0.777 | -646 |
| 1-2R | 943 | 30.5 | 54.4 | -0.264 | -249 |
| 2-4R | 989 | 83.5 | 28.6 | +0.845 | +835 |
| >= 4R | 844 | 98.8 | 6.1 | +5.472 | +4619 |

### Sessions held

| Group | Trades | Win % | Break-even win % | Avg R | Total R |
|---|---|---|---|---|---|
| 1-5 | 1100 | 2.6 | 80.5 | -0.828 | -911 |
| 6-20 | 1771 | 14.9 | 34.2 | -0.477 | -844 |
| 21-60 | 1833 | 53.4 | 22.3 | +0.877 | +1608 |
| 61+ | 786 | 93.8 | 8.2 | +3.933 | +3091 |

### Triple-barrier label (+2R first / stop first / 20 sessions) against the trade's own result

| Barrier | lost | won |
|---|---|---|
| +2R first | 187 | 1061 |
| neither in 20 | 1348 | 942 |
| stop first | 1947 | 5 |

