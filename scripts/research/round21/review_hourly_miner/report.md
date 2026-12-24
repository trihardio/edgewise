# Review of hourly_miner, claim "six" (round 21)

**Verdict: HOLDS.** The claimed return is real for this rule on this data. No use of future data was found. Expect less than the headline: the same idea with another random search made 21% a year,
Sharpe 1.40, and December 1-21, 2026 lost 7%. It remains a close relative of round 20's daily miner, not a new source of income.

| Version (1x, after costs, 2022 to Nov 2026) | 2022 | 2023 | 2024 | 2025 | 2026 | A year | Sharpe | Fall |
|---|---|---|---|---|---|---|---|---|
| Lab file | +3 | +26 | +28 | +37 | +47 | 28.0% | 1.66 | 18.5% |
| **Lab's formula sets, my account and prices, settings chosen again each January** (mean of 4 paths) | +10 | +20 | +27 | +56 | +38 | **30.0%** (27.5 to 31.8) | **1.73** | 12.4% |
| the same at 2x cost (one path) | -1 | +14 | +18 | +49 | +29 | 21.1% | 1.29 | 14.0% |
| All eight sets, lab's settings, my account (mean of 10 paths) | +13 | +19 | +44 | +25 | +56 | 31.0% | 1.75 | 12.5% |
| **My own facts, grammar and 12,000 formulas, from raw bars** (mean of 4 paths) | +26 | +9 | +16 | +40 | +15 | **21.0%** | **1.40** | 9.8% |
| my own at 2x cost (one path) | +8 | -6 | 0 | +30 | +8 | 7.1% | 0.54 | 23.1% |

## What was rebuilt, and how
1. `my_build.py`, `my.c`, `my_run.py`: own panel from raw hourly bars (682 coins, dead ones included), 42 facts, 14 states, own formula grammar, search, January picks and account. Written before the lab's code was
   opened. It is not the same grammar, so it tests the idea, not the exact number. Daily correlation with the lab's sets on my account: 0.75.
2. `replay.py`, `attack.py`, `attack2.py`, `final_chain.py`: the lab's saved yearly targets in my account, on my own prices and funding. The step from raw bars to the lab's own facts and picks was **read, not rebuilt**.
3. `leak.py`: with everything after 1 July 2024 replaced by noise, 250 lab formulas give the same daily results before that date (change 0.0).

## Gaps, explained
- **2022, +3% against about +10%:** Binance's archive has no bars for many coins on 26-28 February and 1-2 April 2022 (120 hours). The lab's account trades in those hours at prices nobody printed and loses the
  price move across the hole. Mine cannot trade there and carries the position. The two accounts first differ on 25 February 2022. On identical targets, three paths (`gap6.py`): lab 6.0, 6.6, 4.6; the lab's own arrays
  with the hole handled 10.2, 16.8, 16.0; mine 10.2, 15.6, 14.2. 2024 has no hole and is equal (30.7 and 30.4). The fault works against the lab.
- **Path luck:** the average position is about 1% of the account and the band is 1.5%, so small changes decide which coins are ever traded. Moving each target by up to 1% shifts a single year by 5 to 15 points and the
  whole result by about 4 points a year. The lab's 28.0% and 18.5% fall are one draw. Quote the average.
- **Whole-year scaling of the sets:** scaling by the past only does not lower the result (32.4% against 33.0%, both with jitter).
- **"The profit sits in coins ranked 51 to 100" is overstated.** The lab removed the small coins without making long and short equal again, so its 2.7% is mostly a market bet. Neutral again: top 50 alone 25.7%,
  Sharpe 1.27, fall 27%, 2025 -10%; ranks 51 to 100 alone 28.0%, Sharpe 1.11, fall 40%. It needs both halves.
- The rule text says "long the high half and short the low half". The code weights by rank within the half (70% of formulas) or takes the top and bottom fifth (30%).

## Attacks (lab's sets, past-only scale, lab's settings)
- One, two, four, twelve hours late: Sharpe 1.73, 1.80, 1.60, 1.45. Alts at 25 bps a side in all: 1.57. No coin above 5%: 1.85. All 90 account settings: 0.51 to 1.80, median 1.37.
- Not market exposure: slopes to the average coin and BTC -0.02 and 0.02; 28% a year left (weekly t 4.1). Longs alone Sharpe 0.08, shorts alone 0.85: it only works as a pair.
- **It leans on a few coins each year:** the five best coins make 52% to 105% of a year's sum (known only afterwards). About half of all coins traded earn (71 of 143 in 2022, 155 of 293 in 2026), and no coin gave more than 6.4 points.
- **December 1-21, 2026: -7.2%** (lab -6.8% with the late spot data). Only 1 of about 1,775 stretches of 21 days since 2022 was as bad. The lab's "about two normal swings" is right in size but sounds milder than it is.
- **Sameness:** weekly correlation with corrected Miner All 0.65 to 0.70. After Miner All 14.6% a year is left (t 2.9); after Miner All, Flow Machine and the ML average 7.3% (t 1.5).

## Not checked
The lab's facts and January picks from raw bars with my own code; its shuffled-coin runs; the 2x and 3x size figures; the equal-risk mix (2.71 and 2.69); how much rounds 17 to 20, which saw the same years, shaped the choice of facts.

## Files
`returns_six_corrected.csv` = one of the four paths (29.1%, Sharpe 1.69 to November), plus December 1-21 with the lab's 2026 settings and without the late spot data: 26.8% a year, Sharpe 1.58 in all.
The large arrays in `data/` were deleted; `my_build.py`, then `my_run.py search ...` and `my_run.py acct`, `replay.py`, `attack.py`, `final_chain.py` make them again.
Use: at most a replacement for Miner All, not one more book beside it.
