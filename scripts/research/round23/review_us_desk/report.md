# Review us_desk (25 December 2026)

**Both claims hold. My own rebuild makes 42.0% a year (lab 40.4) for the US Desk and 45.1% (lab 44.6) with Engine A inside.** For an account that starts at $100,000 and is left to grow, plan 34.5% and 37.5%: the lab's order caps assume that the account is still $100,000 in 2026.

Built first without the lab's code: event list from round 22's repaired table, own day score, own one-pot simulator (`myscore.py`, `prep.py`, `desk.py`). Not independent: the table, its 98 facts, the 21-session scores (`grand9_new_drop`), the tree learner (`gbm.py`) and Engine A's weights are the round's shared files. The tested versions on my side: about 70 runs of the account and 30 shuffles.

| 2016 to 21 December 2026, after costs | a year | Sharpe (over bills) | fall | 2x costs | 16 17 18 19 20 21 22 23 24 25 26 |
|---|---|---|---|---|---|
| Filing Drift alone, my rebuild (lab 23.5%) | 23.4% | 2.42 (2.16) | 6% | not run | 15 28 15 23 28 10 33 22 28 28 28 |
| **US Desk, my rebuild** | **42.0%** | **3.21 (3.01)** | **9%** | **28.6%** | 25 45 51 58 32 16 60 49 38 36 57 |
| the same, $100,000 in 2016 left to grow | 34.5% | 2.97 (2.74) | 9% | 24.5% | 26 42 44 46 29 13 48 34 33 28 40 |
| **US Desk with Engine A, my rebuild** | **45.1%** | **3.21 (3.01)** | **10%** | **31.4%** | 26 48 48 61 40 21 53 53 40 48 60 |
| the same, left to grow | 37.5% | 2.96 (2.75) | 9% | not run | 27 45 42 49 37 18 43 38 35 39 41 |

Against Filing Drift alone in my simulator: +14.3 points a year (t 7.9), at equal swings +7.5 (t 5.0). Daily correlation with the lab's file 0.97.
In round 22's six books (its own judge, `pf2.py`): +1.9 / +2.0 points of planned growth in place of Filing Drift (lab +1.5 / +1.5), +1.5 / +1.7 with Engine A in place of both (lab +1.2 / +1.4). Tested 2022-26 at equal swings +1.2 (t 0.7) and +2.6 (t 1.5): not proven. As a growing account +1.4 and +0.8.

## Faults in the claim
1. **The hedge is written down wrongly.** The code uses 63 sessions in 2016-19 and 126 in 2020-25, not 21 and 63 (`acct.py`, row numbers of `SIG`). Built as described the desk makes 37.3%, Sharpe 2.85, fall 13%, and Filing Drift alone 19.4 instead of 23.4%. My own January choice also lands on 126 from 2019 on (42.4%). The mean of the three filters makes 40.8%, so the result does not hang on the choice. Wire 63 / 126, or the mean.
2. **The account is held at $100,000.** See the table; at $300,000 36.2%, at $1 million 30.4%.
3. **"Only if results came out at most 2 sessions before" is not what runs.** Reports for which no results release was found pass too (3% of picks). Strictly as described: 41.1%.
4. **Companies priced only by the SEC are silently left out of Report Day** (their daily money is missing, so the cap is zero). With their money from the repaired table they are 520 of my 4,948 trades and earn +1.00% against +0.79%. No flattery; without them 39.6%.
5. **The keep rule decides little.** 200 trades drawn by whole days: a book as good as the past falls under +0.20% in 22% of draws and under zero in 12%; a book with no edge passes in 35%. January to June lost slightly in 2020, 2021 and 2022. Judge the mean over IWM, or wait for about 400 trades.

## What I tried to break
- **Openings before 2022 (not measured by the lab).** 300 random picks of 2017-21 on LSE minutes, 299 found (living companies): table's opening to close +0.69%; bought at the first trade from 09:31 +0.81%, 09:32 +0.71%, 09:35 +0.47%, 09:40 +0.42%. The first print does not flatter those years, but the gain fades within minutes. Bought 16 bps worse every day the desk makes 39.1%, 50 bps worse 33.2%, at 85 bps a round trip 30.3%.
- **Future data.** Scores rank only against earlier sessions, models train on earlier years, facts end the evening before the purchase (also for Session Reports), market value uses unadjusted prices. Three trades relied on a release accepted between 09:00 and 09:30; without them nothing changes. Engine A's weights a day late: 43.9%.
- **Score.** My own fit correlates 0.98 with the lab's day score; with the lab's score in my simulator 41.9%. The gain rises step by step with the score (-0.34% under .50, +0.67% at .90-.95, +1.94% over .98, over IWM).
- **Luck.** 30 shuffles of both report scores: mean 17.2%, best 20.5%.
- **A few trades.** Report Day's points 165; without the best 50 trades 92, without the best 20 of 1,211 days 109 (t by day 7.3). All moves over 15% taken out: 37.9%.
- Session Reports add 2.3 points a year (39.7 to 42.0), but lost a little in 2025 and made nothing in 2026.

## Not checked
Real opening auctions of dead companies; ticks before 2022 (only minutes exist); the rebuild of the 98 facts and of Engine A's weights from raw filings and prices; the lab's margin percentages against a real broker.

Files: `r6.py` (main table, `data/r6.txt`), `r7.py` (breaking tests), `r8.py` (timing), `early.py`, `early2.py` (openings 2017-21), `pf2.py`, `last.py`. `r1.py` and `r2.py` are my first blind runs: a cap that did not grow with the account and the hedge as described gave 28%.
Returns: `returns_us_desk_without_engine_rebuilt.csv`, `returns_us_desk_rebuilt.csv`, and the two `_compounding.csv`.
