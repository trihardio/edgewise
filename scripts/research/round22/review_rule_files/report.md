# Review of lab rule_files (round 22, 24 December 2026)

Own signals and own accounts from the shared IDX tables; the lab's code was opened only after my first rebuild of each rule. The task named notes of an earlier attempt: that folder did not exist, so all of this is new.

| Claim | Lab | Mine | Verdict |
|---|---|---|---|
| IDX Year-High Leaders, rolling | 34.9% a year, Sharpe 1.70, fall 23.4 | **27.9, 1.65, 26.0** | **WEAKER** |
| The same file, fixed rule | 33.9, 1.82, 27.1 | 31.5, 1.64, 27.2 | holds |
| IDX Opening Range Break v4 | 41.8, 2.16, 14.4 | 42.3, 2.12, 15.3 | **HOLDS**, as a moonshot |

## IDX Year-High Leaders
**The rule is real, the rolling number is too high.** My engine and the lab's agree (median by strength floor 1, 2, 3, 4: 17.3, 25.9, 30.2, 28.1 against 16.6, 25.4, 30.8, 28.4). Two things take the 34.9 down:
1. **The yearly choice is close to a tie.** The lab's procedure picked floor 3 every year; the same procedure in my engine mostly picks floor 4. That gives 29.3.
2. **The account never grows.** The lab measures lots and the 5% volume limit as if it stayed at Rp 100 million for 14 years, while returns compound. A real account that grows: 27.9 (five random orders, 25.0 to 29.9).

Floors 3 and 4 were added after the first grid was seen (the lab says so). Without them the chain makes **23.5% a year with a 37.3 fall**. That is the clean rolling proof.

| Year | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Corrected chain | 9.5 | -1.7 | -1.4 | 62.7 | 25.9 | 2.2 | -0.8 | -3.1 | 169.3 | 12.6 | 7.7 | 55.2 | 216.9 | -9.3 |

What did not break it (fixed file, 31.9 as the mean of five orders): one session late 27.5; filled at the next close 29.4; double costs 22.7 with a 46.5 fall; triple 16.6; from 2015, when opens are real, 35.8. Random stocks near their high make 7 to 22, under strength 3 3 to 19, any liquid stock loses. IHSG made 1.3 a year and explains little (beta 0.23).
What to know: without 2025 the chain makes 19.2. The ten best of 741 trades give 37% of the summed return. A constant Rp 5 billion account makes 22.0. The exchange published no open for 92 to 96% of 2020-24 bars, so Yahoo's is used; the day's close instead gives 29.9. Up to 46 dead names are still missing before 2020.
Same bet as 52-week Leaders (lab's chain 0.73, corrected 0.65). Half in each: 31.1, Sharpe 1.87, fall 22.5, against 33.6, 1.73, 30.8 for Leaders alone.

## IDX Opening Range Break v4
**The arithmetic holds.** Trades on the same stock and day return the same (correlation 1.0 in both periods). First period 29.7 a year (nine accounts 22.4 to 36.0), second 60.1 (55.0 to 79.2). By year 2020 53.8, 2021 38.7, 2022 -3.0, 2025 99.8, 2026 7.5. Double costs 17.3 and 47.7; an hour late 28.8 and 62.3.
- **A fault that hardly matters:** the engine's lock test compares an hourly bar with the bar before, so a stock held at its daily limit since the hour before counts as free. With true daily limits the lab's own code gives 22.4 and 76.4 instead of 25.2 and 73.0. It is in the app (`backtest/engine.py`, `_locks`) and worth repairing.
- **Most of it is not the opening range.** 20 accounts each: the rule 40.1, a random hour in the same strong state on the same days 29.6 (10% of these beat the rule), on any day of the state 23.5 (5%).
- **It is a few rallies, not 161 independent days.** Trades that do not overlap: 7 stretches in 2020-22, 11 in 2025-26. In the first period the average entry day without its five best is -0.6%.
- **Other years probably look worse.** The same state and exit on daily bars (a rough stand-in, not the claim) makes 2.5 a year with a 38 fall in 2013-19 and 11.9 from 2023 to April 2025. It matches the first hourly period (24.3) but catches only 22.3 of the second period's 60, and a few trades move it a lot. So it is a warning, not a measurement: 42 a year comes from two good stretches, and an average year would probably bring less.
- Not checked: the lab's figure for the app's 5-day and 15-day limits. Hourly bars end on 27 November 2026; the rule had no position after February.

## My own errors, found and repaired
I first kept Kaggle's filler rows (hours without a trade), which tightened the stops and doubled the first-period fall. A lock test of mine was too strict and showed a loss that was not there. Neither is in the numbers above.

## Files
`yhl.py` rule and account, `yhl2.py` stresses and luck, `yhl4.py` prices and opens, `yhl5.py` account size, `yhl6.py` rolling chain, `cmp.py` against Leaders; `orb.py` rule and account, `orb2.py`, `orb4.py`, `orb5.py` stresses and luck, `orb3.py` daily stand-in, `match.py` trade by trade, `labrun.py` the lab's code with daily limits.
Returns: `returns_year_high_leaders_corrected.csv`, `returns_year_high_leaders_first_grid.csv` (without the late floors), `returns_opening_range_v4_corrected.csv` (rebuild, to 27 November).
