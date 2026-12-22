# Review of lab "trend" (2026-12-22)

**Answer.** Both results are real arithmetic, with no look-ahead, missing dead coins or missing costs found. Both headlines are on the
lucky side of what the rule gives, and neither shows an edge after 2021. Verdict: **WEAKER** for both.

I rebuilt the price panel from the raw Binance files (December 2026 from Binance's public endpoint), the rule, the simulator, the
yearly choice and the joint account in my own code before reading the lab's.

| 1x, after costs | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | a year | Sharpe | worst fall | 2022 on, a year |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Rotation, lab | +258 | +537 | -24 | +30 | +42 | -6 | +21 | +67 | 1.51 | 39 | +9.6 |
| Rotation, my rebuild | +337 | +382 | -29 | +44 | +32 | -17 | +12 | **+60** | 1.34 | 45 | **+4.8** |
| Rotation, lab's versions in my engine | +228 | +549 | -23 | +46 | +36 | -7 | +15 | +66 | 1.50 | 40 | |
| With BTC/ETH trend, lab | +457 | +636 | -36 | +42 | +46 | +4 | +20 | +83 | 1.54 | 48 | +10.9 |
| With BTC/ETH trend, my rebuild | +568 | +442 | -40 | +58 | +42 | -4 | +15 | **+77** | 1.46 | 48 | **+8.4** |
| BTC above its 100-day mean | +167 | +77 | -21 | +82 | +64 | +4 | +1 | +42 | 1.06 | 39 | +20.1 |

## Why the numbers differ
- The simulators agree. The lab's yearly versions in my engine give +66%, and the daily returns correlate 0.99 with the lab's file.
- The gap is which 20 versions get picked. Small window conventions (how many bars a 30-day median or volatility needs) change 3 to 8
  of the 20 each year. In most years 26 to 48 versions sit within 0.05 Sharpe of the cut-off or above it.
- I dropped a random 10% of the earlier months before each yearly choice, 100 times. The chain gave +55% a year in the middle case, +38% to
  +70% for the middle 90%, and beat the lab's +67% in 11% of tries. From 2022 the same tries gave -4% to +11%, middle +4%.
- The lab left out 224 versions (top-2 coins with an alt gate) without saying so in the rule. The rest of the grid matches, 6,720 versions.

## Attacks on the rotation (my rebuild, +60% a year)
| Test | a year | 2022 on |
|---|---|---|
| Costs x2 / x3 | +44 / +30 | -5 / -14 |
| Filled 1 hour / 3 hours after the open | +60 / +58 | +7 / +6 |
| One day late | +46 | +2 |
| Lose half on any held coin that stops trading | +59 | +4 |
| Coins the name filter lost (JUP, S, T, W, A, C, D, F, G, SYRUP, U) added back | +62 | not split out |
| Without 2021 | +33 | |
| Without its best 10 / 20 days | +37 / +21 | |
| Choose 1 to 100 versions by Sharpe | +53 to +70 | -5 to +8 |
| Choose 1 to 100 by return/drawdown or by return | +31 to +85, falls 66% to 97% | -47 to -8 |
| Average of all versions | +31 | -13 |

- **Random coins** (100 draws, same gates, slots and sizes): the rule beat all of them over the full chain (+60% against +29% on average).
  From 2022, 41% of random draws did as well or better (lab said 13%).
- **Against BTC trend:** from 2022 the rotation's extra return is -4% a year (t = -0.3). With the sleeve added it is -5% (t = -0.4). Over
  2020 to 2026 it is +30% and +31% (t = 2.4 and 2.7), so all of it was earned in 2020 and 2021.
- The universe holds 105 tokenised US stocks (AAPLB, AMDB and so on) in 2026. They are not coins, but the effect is nil.

## Joint account
- Costs x2: +58% a year, -3% from 2022, 58% fall. Without 2021: +47%.
- The BTC/ETH sleeve alone makes +31% a year (Sharpe 1.11). The two sleeves correlate 0.67 by month.
- BTC trend scaled to the same volatility makes +47% a year, and +22% from 2022 against +8% for the joint account.
- Short versions had no funding data before 2020, so the first choices treat it as zero. Long-only versions give the same (+78%).

## Leverage on my series (10% a year financing above 1x)
| | a year | worst fall | chance of losing half in 3 years: all years / 2022 on |
|---|---|---|---|
| Rotation 1x / 2x | +60 / +113 | 45 / 73 | 4% / 22%, then 25% / 60% |
| Joint 1x / 2x | +77 / +142 | 48 / 79 | 4% / 21%, then 28% / 62% |

## What to expect
Plan on about +4% to +10% a year at 1x in a market like 2022 to 2026, with a 45% fall, not +67%. It pays when alts run as in 2020 and 2021. BTC
above its 100-day mean is the better rule since 2022, and simpler.

## Not checked
The lab's Coinbase, perp, 4-hour start-time and "never own the best coins" runs. Whether the ideas in the grid (such as the 100-day BTC gate) were known to
work before testing cannot be undone by any rebuild.

## Files
`panel.py`, `sim.c`, `rot.py grid`, `run1.py` (chain), `run2.py` (gap), `checks.py`, `checks2.py`, `luck.py`, `core.py`, `jitter.py`, `plus.py`, `lev.py`.
Returns: `returns_rotation_rebuilt.csv`, `returns_rotation_plus_core_rebuilt.csv`. These are independent rebuilds, not repairs of a fault.
