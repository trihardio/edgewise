---
type: backtest
date: 2026-12-13
market: [us, forex, crypto]
strategy: "[[LIT AMD Inducement]]"
status: done
verdict: no version passes; the NQ stack made +0.164R on 2023-26 validation but fails 2 of 13 paper-route items; every forex, BTC/ETH, alt and memecoin version fails on design
tags: [backtest, intraday, ict, lit, amd, inducement, nq, forex, crypto, monte-carlo]
source: claude
updated: 2026-12-13
---
# LIT AMD Inducement: NQ, forex and crypto (2026-12-13)

The narrative is in [[2026-12-13 LIT AMD research]] and the rule in [[LIT AMD Inducement]] (D-197). Every number
below comes from the run files under `data/results/research/lit_amd/` (r1, r2, r3 `summary.json`, trade parquet),
made by `scripts/research/lit_amd/` (`PREREG.md` sha256 7dc67b01…, `DEVIATIONS.md` D1-D2, `REVIEW.md`).

**Data:**
- NQ: CME Nasdaq-100 futures, continuous front month, 1m, from LSE Data (`futures/NASDAQ100`), 2017-01 to 2026-12-11.
  It matches Yahoo NQ=F: price ratio 1.000 and 5m return correlation 0.998 in December 2026.
  It rolls at the Sunday/Monday open with a 1.2-1.4% gap, and no trade is held across a break.
- ES: 1m, same source (SMT partner).
- Forex: EURUSD, GBPUSD, USDJPY and AUDUSD 1m from LSE Data. AUDUSD 2017-21 has 7-17% flat bars; the rest have ≤5%.
- Crypto: BTC/ETH Binance perp 1m 2020-2026. Alts and memecoins: 15m bars of the point-in-time top-100 perps, by month.

**Costs (all results also at 2x):**
- NQ: 1 tick + $2.25 a side.
- Forex: 1 bp a fill (`markets.yaml`).
- Crypto: 0.05% taker + 2 / 10 / 100 bps slippage a side (majors / alts / memecoins).

**Simulator:**
- Entries at the next open. Limits and targets fill only on a trade through by one tick.
- When a bar hits both stop and target, the stop counts.
- R is measured against the planned risk (decision close or order level to stop).
- Reconciled with `src/edgewise/backtest/engine.py`: 98.9% of 3,901 shared trades within 0.01R in the engine's
  convention.
- The causality test (truncate at the decision bar, same signal) passed on all six NQ versions.

## Round 3: the only finalist, NQ stack (E2 F-BOS, NY AM sweep, POI, break-even at +1R, costs ≤10% of risk)
| | Design 2017-22 | Validation 2023-26 |
|---|---|---|
| Trades (a year) | 74 (13.7) | 75 (19.6) |
| Mean R 1x [2x] | +0.111 [+0.067] | +0.164 [+0.130] |
| Win rate (break-even win rate) | 41.9% (37.1%) | 42.7% (35.6%) |
| Profit factor | 1.22 | 1.35 |
| t-stat | 0.77 | 1.14 |
| Random control / shifted control | −0.012 / +0.005 | −0.064 / −0.176 |
| Bootstrap mean R 5 / 50 / 95% | −0.133 / +0.105 / +0.351 | −0.071 / +0.161 / +0.399 |
| Max drawdown at 1% risk 5 / 50 / 95% | 4.2 / 8.1 / 15.8% | 4.0 / 7.2 / 13.8% |
| P(−5R before +5R) | 0.31 | 0.23 |
| By regime (SMA200 of NQ) | bear 31 tr +0.332, bull 43 tr −0.049 | bear 10 tr +0.160, bull 65 tr +0.165 |
| By year (validation) | | 2023 14 tr +0.163 · 2024 21 tr +0.190 · 2025 20 tr +0.179 · 2026 20 tr +0.123 |
| Without its best 10 days | | −0.147 |
| Demo 100,000 at 0.25% / 1% risk | | +3.09% (DD 1.31%) / +12.45% (DD 5.15%), 75 trades taken, none skipped |
| CPI / NFP / FOMC days | | 8 trades −0.604; other days 67 trades +0.256 |

**Paper-route rule (D-188):** fails 2 of 13 items:
- design bootstrap 5th percentile −0.133R (must be > 0);
- validation without the best 10 days −0.147R (must be > 0).

Everything else holds:
- Design: trades, profit factor, 2x costs, both controls beaten.
- Validation: trades, mean, 2x costs, profit factor, random control beaten, 4 of 4 years positive.

**Full `backtest_gates`:** fail on trades (75 < 100); profit factor, drawdown, expectancy and OOS/IS pass.

**Versions tried:** 80 in all: 30 in round 1 and 50 in round 2 (lever runs, stacks and best single levers).
- Per group: NQ 16, forex 15, BTC/ETH 17, alts 16, memecoins 16.
- BTC/ETH went one over its cap of 16 (DEVIATIONS D3); it failed on design either way.
- One validation read was made, NQ only.
## Round 1: the literal rule, design data only (30 versions)
| Group | Version | Trades | Fill | Mean R | Mean R 2x | Gross R | Median cost/R | Win | PF | Trades a year |
|---|---|---|---|---|---|---|---|---|---|---|
| NQ | E1_all | 5624 | 0.76 | -0.2071 | -0.3177 | -0.096 | 0.07 | 0.356 | 0.703 | 939.3 |
| NQ | E1_ny | 921 | 0.67 | -0.2122 | -0.3132 | -0.111 | 0.066 | 0.343 | 0.707 | 154.0 |
| NQ | E2_all | 7400 | 1.0 | -0.2329 | -0.4033 | -0.062 | 0.12 | 0.309 | 0.708 | 1235.9 |
| NQ | E2_ny | 568 | 1.0 | -0.173 | -0.2937 | -0.052 | 0.081 | 0.349 | 0.764 | 95.0 |
| NQ | E3_all | 6164 | 1.0 | -0.2956 | -0.5744 | -0.017 | 0.236 | 0.177 | 0.714 | 1029.4 |
| NQ | E3_ny | 670 | 1.0 | -0.2263 | -0.4229 | -0.03 | 0.148 | 0.222 | 0.755 | 112.0 |
| Forex (4 majors) | E1_all | 24444 | 0.765 | -0.5172 | -0.9679 | -0.067 | 0.368 | 0.356 | 0.441 | 4082.4 |
| Forex (4 majors) | E1_ny | 3345 | 0.611 | -0.4277 | -0.762 | -0.093 | 0.287 | 0.348 | 0.507 | 558.6 |
| Forex (4 majors) | E2_all | 37753 | 1.0 | -0.8823 | -1.7474 | -0.017 | 0.685 | 0.282 | 0.351 | 6305.1 |
| Forex (4 majors) | E2_ny | 3668 | 1.0 | -0.5015 | -1.0138 | 0.011 | 0.44 | 0.332 | 0.505 | 612.6 |
| Forex (4 majors) | E3_all | 28011 | 1.0 | -1.731 | -3.4859 | 0.024 | 1.516 | 0.159 | 0.259 | 4678.1 |
| Forex (4 majors) | E3_ny | 3216 | 1.0 | -1.0542 | -2.1995 | 0.091 | 1.002 | 0.191 | 0.401 | 537.1 |
| BTC/ETH | E1_all | 9503 | 0.789 | -0.4074 | -0.799 | -0.016 | 0.305 | 0.379 | 0.526 | 3169.8 |
| BTC/ETH | E1_ny | 1235 | 0.617 | -0.4063 | -0.7978 | -0.015 | 0.29 | 0.375 | 0.529 | 412.7 |
| BTC/ETH | E2_all | 15249 | 1.0 | -0.7458 | -1.482 | -0.01 | 0.573 | 0.29 | 0.399 | 5086.5 |
| BTC/ETH | E2_ny | 1578 | 1.0 | -0.6664 | -1.314 | -0.019 | 0.504 | 0.29 | 0.433 | 526.4 |
| BTC/ETH | E3_all | 13685 | 1.0 | -1.6703 | -3.4149 | 0.074 | 1.354 | 0.158 | 0.285 | 4564.8 |
| BTC/ETH | E3_ny | 1434 | 1.0 | -1.42 | -2.8681 | 0.028 | 1.181 | 0.172 | 0.317 | 478.3 |
| Alts (PIT top-100) | E1_all | 30789 | 0.782 | -0.1618 | -0.285 | -0.039 | 0.103 | 0.412 | 0.672 | 13697.5 |
| Alts (PIT top-100) | E1_ny | 5079 | 0.193 | -0.2003 | -0.3255 | -0.075 | 0.105 | 0.396 | 0.615 | 2259.6 |
| Alts (PIT top-100) | E2_all | 36963 | 1.0 | -0.208 | -0.4144 | -0.002 | 0.173 | 0.362 | 0.7 | 16444.3 |
| Alts (PIT top-100) | E2_ny | 4042 | 1.0 | -0.2565 | -0.4504 | -0.063 | 0.162 | 0.354 | 0.624 | 1802.6 |
| Alts (PIT top-100) | E3_all | 40289 | 1.0 | -0.4735 | -0.9563 | 0.009 | 0.406 | 0.215 | 0.59 | 17923.9 |
| Alts (PIT top-100) | E3_ny | 5598 | 1.0 | -0.4505 | -0.8864 | -0.015 | 0.368 | 0.232 | 0.587 | 2490.5 |
| Memecoins (PIT top-100) | E1_all | 796 | 0.788 | -0.95 | -1.9477 | 0.048 | 0.794 | 0.182 | 0.079 | 355.9 |
| Memecoins (PIT top-100) | E1_ny | 129 | 0.188 | -0.8199 | -1.6793 | 0.04 | 0.731 | 0.186 | 0.107 | 58.0 |
| Memecoins (PIT top-100) | E2_all | 873 | 1.0 | -1.6554 | -3.2959 | -0.015 | 1.413 | 0.147 | 0.064 | 390.8 |
| Memecoins (PIT top-100) | E2_ny | 102 | 1.0 | -1.6389 | -3.1072 | -0.171 | 1.289 | 0.118 | 0.06 | 45.8 |
| Memecoins (PIT top-100) | E3_all | 951 | 1.0 | -3.7495 | -7.5422 | 0.043 | 3.226 | 0.115 | 0.055 | 425.2 |
| Memecoins (PIT top-100) | E3_ny | 125 | 1.0 | -3.2089 | -6.3786 | -0.039 | 2.6 | 0.12 | 0.044 | 56.2 |

## Round 2: one lever at a time on each group's pick, then the stack (design data only)
| Group | Pick (mean R) | Lever | Trades | Mean R | Win | PF |
|---|---|---|---|---|---|---|
| NQ | E2_ny (-0.173) | L1_smt | 161 | -0.2048 | 0.317 | 0.732 |
| NQ | E2_ny (-0.173) | L2_poi | 114 | -0.0778 | 0.412 | 0.883 |
| NQ | E2_ny (-0.173) | L3_news | 59 | -0.0384 | 0.356 | 0.945 |
| NQ | E2_ny (-0.173) | L4_window | 1565 | -0.2354 | 0.328 | 0.698 |
| NQ | E2_ny (-0.173) | L5_rr2 | 231 | -0.3114 | 0.229 | 0.648 |
| NQ | E2_ny (-0.173) | L6_be | 571 | -0.1184 | 0.312 | 0.804 |
| NQ | E2_ny (-0.173) | L7_cost | 345 | -0.0039 | 0.391 | 0.994 |
| NQ | E2_ny (-0.173) | L8_trend | 274 | -0.2613 | 0.314 | 0.659 |
| NQ | kept ['L2_poi', 'L6_be', 'L7_cost'] | **stack** (L2_poi+L6_be+L7_cost) | 74 | 0.1108 | 0.419 | 1.221 |
| NQ | kept ['L2_poi', 'L6_be', 'L7_cost'] | **single_L7_cost** () | 345 | -0.0039 | 0.391 | 0.994 |
| NQ | kept ['L2_poi', 'L6_be', 'L7_cost'] | **stack@2x** (L2_poi+L6_be+L7_cost) | 74 | 0.067 | 0.419 | 1.127 |
| NQ | kept ['L2_poi', 'L6_be', 'L7_cost'] | **single_L7_cost@2x** () | 345 | -0.0568 | 0.391 | 0.915 |
| Forex (4 majors) | E1_ny (-0.4277) | L1_smt | 584 | -0.434 | 0.339 | 0.568 |
| Forex (4 majors) | E1_ny (-0.4277) | L2_poi | 1599 | -0.402 | 0.356 | 0.498 |
| Forex (4 majors) | E1_ny (-0.4277) | L3_news | 391 | -0.4858 | 0.315 | 0.454 |
| Forex (4 majors) | E1_ny (-0.4277) | L4_window | 7285 | -0.5047 | 0.349 | 0.456 |
| Forex (4 majors) | E1_ny (-0.4277) | L5_rr2 | 1376 | -0.5441 | 0.265 | 0.482 |
| Forex (4 majors) | E1_ny (-0.4277) | L6_be | 3377 | -0.4126 | 0.312 | 0.484 |
| Forex (4 majors) | E1_ny (-0.4277) | L7_cost | 180 | -0.1651 | 0.422 | 0.714 |
| Forex (4 majors) | E1_ny (-0.4277) | L8_trend | 1817 | -0.4844 | 0.331 | 0.459 |
| Forex (4 majors) | kept ['L1_smt', 'L7_cost'] | **stack** (L7_cost) | 180 | -0.1651 | 0.422 | 0.714 |
| Forex (4 majors) | kept ['L1_smt', 'L7_cost'] | **stack@2x** (L7_cost) | 180 | -0.2452 | 0.422 | 0.606 |
| BTC/ETH | E1_ny (-0.4063) | L1_smt | 460 | -0.7529 | 0.267 | 0.409 |
| BTC/ETH | E1_ny (-0.4063) | L2_poi | 656 | -0.3007 | 0.404 | 0.605 |
| BTC/ETH | E1_ny (-0.4063) | L3_news | 105 | -0.4144 | 0.343 | 0.505 |
| BTC/ETH | E1_ny (-0.4063) | L4_window | 2648 | -0.4259 | 0.384 | 0.518 |
| BTC/ETH | E1_ny (-0.4063) | L5_rr2 | 561 | -0.688 | 0.25 | 0.399 |
| BTC/ETH | E1_ny (-0.4063) | L6_be | 1240 | -0.4134 | 0.331 | 0.49 |
| BTC/ETH | E1_ny (-0.4063) | L7_cost | 93 | 0.0434 | 0.473 | 1.086 |
| BTC/ETH | E1_ny (-0.4063) | L8_trend | 651 | -0.4241 | 0.379 | 0.519 |
| BTC/ETH | E1_ny (-0.4063) | L9_slow | 509 | -0.3095 | 0.36 | 0.602 |
| BTC/ETH | kept ['L2_poi', 'L9_slow'] | **stack** (L2_poi+L9_slow) | 280 | -0.3329 | 0.364 | 0.555 |
| BTC/ETH | kept ['L2_poi', 'L9_slow'] | **single_L2_poi** () | 656 | -0.3007 | 0.404 | 0.605 |
| BTC/ETH | kept ['L2_poi', 'L9_slow'] | **stack@2x** (L2_poi+L9_slow) | 280 | -0.5528 | 0.346 | 0.39 |
| BTC/ETH | kept ['L2_poi', 'L9_slow'] | **single_L2_poi@2x** () | 656 | -0.598 | 0.384 | 0.372 |
| Alts (PIT top-100) | E1_all (-0.1618) | L2_poi | 19021 | -0.149 | 0.422 | 0.668 |
| Alts (PIT top-100) | E1_all (-0.1618) | L3_news | 3044 | -0.2068 | 0.383 | 0.592 |
| Alts (PIT top-100) | E1_all (-0.1618) | L4_window | 5079 | -0.2003 | 0.396 | 0.615 |
| Alts (PIT top-100) | E1_all (-0.1618) | L5_rr2 | 12698 | -0.2222 | 0.372 | 0.639 |
| Alts (PIT top-100) | E1_all (-0.1618) | L6_be | 30834 | -0.1599 | 0.397 | 0.666 |
| Alts (PIT top-100) | E1_all (-0.1618) | L7_cost | 16731 | -0.0922 | 0.441 | 0.75 |
| Alts (PIT top-100) | E1_all (-0.1618) | L8_trend | 19218 | -0.1509 | 0.415 | 0.694 |
| Alts (PIT top-100) | E1_all (-0.1618) | L9_slow | 8761 | -0.0855 | 0.452 | 0.694 |
| Alts (PIT top-100) | kept ['L7_cost', 'L9_slow'] | **stack** (L7_cost+L9_slow) | 8034 | -0.0788 | 0.456 | 0.698 |
| Alts (PIT top-100) | kept ['L7_cost', 'L9_slow'] | **single_L9_slow** () | 8761 | -0.0855 | 0.452 | 0.694 |
| Alts (PIT top-100) | kept ['L7_cost', 'L9_slow'] | **stack@2x** (L7_cost+L9_slow) | 8034 | -0.1278 | 0.415 | 0.559 |
| Alts (PIT top-100) | kept ['L7_cost', 'L9_slow'] | **single_L9_slow@2x** () | 8761 | -0.1431 | 0.41 | 0.543 |
| Memecoins (PIT top-100) | E1_ny (-0.8199) | L2_poi | 74 | -0.7675 | 0.162 | 0.077 |
| Memecoins (PIT top-100) | E1_ny (-0.8199) | L3_news | 10 | -0.7208 | 0.3 | 0.197 |
| Memecoins (PIT top-100) | E1_ny (-0.8199) | L4_window | 224 | -1.036 | 0.156 | 0.07 |
| Memecoins (PIT top-100) | E1_ny (-0.8199) | L5_rr2 | 65 | -0.9938 | 0.246 | 0.094 |
| Memecoins (PIT top-100) | E1_ny (-0.8199) | L6_be | 129 | -0.8352 | 0.186 | 0.106 |
| Memecoins (PIT top-100) | E1_ny (-0.8199) | L7_cost | 2 | -0.2859 | 0.5 | 0.468 |
| Memecoins (PIT top-100) | E1_ny (-0.8199) | L8_trend | 73 | -0.9136 | 0.205 | 0.114 |
| Memecoins (PIT top-100) | E1_ny (-0.8199) | L9_slow | 43 | -0.4033 | 0.233 | 0.184 |
| Memecoins (PIT top-100) | kept [] | **stack** () | 129 | -0.8199 | 0.186 | 0.107 |
| Memecoins (PIT top-100) | kept [] | **single_L6_be** () | 129 | -0.8352 | 0.186 | 0.106 |
| Memecoins (PIT top-100) | kept [] | **stack@2x** () | 129 | -1.6793 | 0.07 | 0.009 |
| Memecoins (PIT top-100) | kept [] | **single_L6_be@2x** () | 129 | -1.6942 | 0.07 | 0.009 |

- NQ: finalists ['stack']
- Forex (4 majors): finalists none (design mean below +0.10R or not positive at 2x costs)
- BTC/ETH: finalists none (design mean below +0.10R or not positive at 2x costs)
- Alts (PIT top-100): finalists none (design mean below +0.10R or not positive at 2x costs)
- Memecoins (PIT top-100): finalists none (design mean below +0.10R or not positive at 2x costs)

## Notes
- Gross R is the mean before costs. In round 1 it is about 0 or below in every group.
- Memecoins had 3 coins in their design window (DOGE, 1000SHIB, PEOPLE). Their L7 cost cap left 2 trades, because
  100 bps a side needs stops wider than 21%.
- An SMT lever kept for forex (−0.434R against its own E2 baseline of −0.502R) cannot sit on the E1 pick, so the
  stack left it out (DEVIATIONS D2 item 8).
