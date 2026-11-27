---
type: journal
tags: [screener, lessons]
---
# Screener Lessons

What the screener's paper decisions taught so far. The block between the markers is rewritten by
`edgewise.screener.learn` after every resolve run; everything outside it is kept as written.
The final-call agent reads this note before it marks candidates take or skip.

<!-- generated:start -->
## Generated 2026-11-26 17:14 UTC

**Sample:** 31 resolved of 112 journaled decisions (81 still open). Takes 0, skips 31. Skips are shadow trades: what the plan would have done. R is gross of fees.

### Results

| Split | Group | n | Win rate | Avg R | Total R |
|---|---|---|---|---|---|
| all | all | 31 | 81% | +0.70 | +21.65 |
| call | take | 0 | - | - | +0.00 |
| call | skip | 31 | 81% | +0.70 | +21.65 |
| market | crypto | 19 | 68% | +0.81 | +15.31 |
| market | idx | 12 | 100% | +0.53 | +6.34 |
| strategy | none | 26 | 77% | +0.58 | +15.07 |
| strategy | strategies/breakout-retest-discount.yaml | 5 | 100% | +1.32 | +6.58 |

### Final calls

No resolved final calls yet.

### Confirmations

Lift = avg R when the confirmation was true minus avg R when it was false.

| Confirmation | n true | Avg R true | Win true | n false | Avg R false | Win false | Lift (R) |
|---|---|---|---|---|---|---|---|
| level | 21 | +0.93 | 90% | 10 | +0.21 | 60% | +0.72 |
| relative_strength | 20 | +0.32 | 70% | 11 | +1.38 | 100% | -1.06 |
| strategy | 0 | - | - | 31 | +0.70 | 81% | - |
| structure | 10 | -0.45 | 40% | 21 | +1.25 | 100% | -1.69 |
| trend | 13 | +1.64 | 100% | 18 | +0.02 | 67% | +1.62 |
| volatility | 28 | +0.69 | 79% | 3 | +0.82 | 100% | -0.14 |
| volume | 21 | +0.76 | 71% | 10 | +0.57 | 100% | +0.20 |

### Weight changes this run

None.

### Worst takes (losers we took)

No losing takes.

### Missed winners (skips that would have won)

- BINANCE:PAXGUSDT short decided 2026-11-23: +2.43R (target). Confirmed: trend, volume, level, volatility. Missing: structure, strategy, relative_strength.
- BINANCE:SOLUSDT short decided 2026-11-23: +2.31R (target). Confirmed: trend, volume, level, volatility. Missing: structure, strategy, relative_strength.
- BINANCE:XRPUSDT short decided 2026-11-23: +2.07R (target). Confirmed: trend, volume, volatility. Missing: structure, strategy, level, relative_strength.
- BINANCE:ETHUSDT short decided 2026-11-23: +1.81R (target). Confirmed: trend, volume, level, relative_strength, volatility. Missing: structure, strategy.
- BINANCE:UNIUSDT short decided 2026-11-23: +1.73R (target). Confirmed: trend, volume, level, volatility. Missing: structure, strategy, relative_strength.
- BINANCE:INJUSDT short decided 2026-11-23: +1.70R (target). Confirmed: trend, volume, level, relative_strength, volatility. Missing: structure, strategy.
- IDX:CUAN long decided 2026-11-23: +1.67R (target). Confirmed: none. Missing: trend, structure, strategy, volume, level, relative_strength, volatility.
- BINANCE:HYPEUSDT short decided 2026-11-23: +1.64R (target). Confirmed: trend, volume, relative_strength, volatility. Missing: structure, strategy, level.
- BINANCE:LINKUSDT short decided 2026-11-23: +1.59R (target). Confirmed: trend, volume, level, volatility. Missing: structure, strategy, relative_strength.
- BINANCE:ZECUSDT short decided 2026-11-23: +1.46R (target). Confirmed: trend, volume, level, relative_strength, volatility. Missing: structure, strategy.
<!-- generated:end -->

## Lessons (written by the reviewer or Rassam)

- 2026-11-27: All 31 resolved calls are shadow skips from the single 2026-11-23 run (0 takes, 0 final calls, 81 still open), so their +0.70R average and 81% win rate do not show that skipping was wrong; the final call should not loosen its skips on this sample.
- 2026-11-27: IDX shadow trades hit target 12 of 12, but 10 of those 12 paid under 1R gross of fees (market average +0.53R); the final call should judge an IDX plan on its R:R after costs, not on this early win rate, while slower trades may still be open.
- 2026-11-27: Watch only, not a rule: structure-confirmed skips averaged -0.45R (40% win, n = 10) against +1.25R without it (n = 21), and trend-confirmed +1.64R (n = 13) against +0.02R (n = 18); this is one run with markets pooled, so the final call should not count structure as enough to take, nor change any weight by hand.

