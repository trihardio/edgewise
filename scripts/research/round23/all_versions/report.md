# Lab all_versions, round 23: which books should hold all versions (25 December 2026)

**Two books should switch: Flow Machine (two layers) and Small Coin Carry (best five versions). Miner All may. The rest should keep what they have.**
Averaging is no free gain. It pays where January cannot tell a good version from a bad one. Where January can tell, it dilutes the good version. None of the switches makes the whole account better: these books are not in it.

One simulator a book, the reviewer's rules, positions of all versions added up in one account, every trade of the sum paid. Each engine first repeated the reviewer's own figure.
Figures: % a year / Sharpe / worst fall %. "t" is for the difference, by week.

## 1. The answer, book by book
| Book (years) | One pick, as it trades now | Averaged | Difference | 2x costs, now and averaged | Do |
|---|---|---|---|---|---|
| **Flow Machine**, layer (2022 to Nov 2026) | 31.9 / 1.87 / 14.7 | best 2 of 4 layers each January: **35.7 / 2.02 / 12.2** | +2.9, t 2.5 | 25.2, 28.7 | **Switch** |
| **Small Coin Carry** (2021 on) | 15.9 / 5.2 / 5.6 | best 5 of 72 each January: **17.7 / 6.1 / 5.2** | +1.6, t 2.8 | 12.6, 14.0 | **Switch** |
| **Miner All**, band (2022 on) | 21.9 / 1.40 / 13.6 | bands 0.1, 0.2, 0.4% at 5 days: **24.1 / 1.51 / 14.0**; all 14: 24.3 / 1.52 / 13.6 | +1.9, t 1.4 | 12.5, 14.9 (all 14: 13.2) | May switch, not proven |
| Unlock Short (2022 on) | 8.1 / 0.65 / 14.9 | 5 horizons at a 20% jump: 15.1 / 1.36 / 10.1; all 80: 16.2 / 1.20 / 12.8 | +5.9, t 1.3 | 6.9, 13.7 | No hurry: today's version, held all along, made 15.8 / 1.41 / 10.3. Stop changing it each January |
| Calm in Bulls (2022 on) | 10.6 / 0.92 / 16.1 | gate chosen each January, its 24 versions: 12.0 / 0.93 / 17.4; all 120: 0.2 | +1.4, t 0.5 | 8.6, 10.3 | Keep |
| Auction Clock (2008 on) | 10.0 / 0.87 / 16.8 | all 216: 9.0 / 0.93 / 11.6; at the same swings 10.4 / 0.90 / 14.2 | +0.4 at equal swings, t 0.4 | 6.3, 6.5 | Keep |
| Crowd Clock (2011 on) | 16.5 / 1.11 / 25.2 | all 1,152: 15.4 / 1.08 / 21.3 | -1.0, t -0.7 | 15.8, 14.7 | Keep |
| Taiwan Sales, main board (2007 on) | 25.8 / 1.01 / 53.9 | all 27: 18.4 / 0.84; nine with the mixed score 23.4 / 1.00 | t -3.4 and -1.6 | 18.0, 10.2 | Keep |
| Taiwan Sales, second board (2015 on) | 29.1 / 1.00 / 33.3 | all 27: 24.2 / 0.94; nine mixed 29.7 / 1.01 | t -1.9 and 0.2 | 22.4, 16.4 | Keep |
| Taiwan on publication day (2015 on) | 40.3 / 1.56 / 39.1 | all 84: 32.5 / 1.31; best five 37.4 / 1.47 | t -2.8 and -1.4 | 32.4, 22.0 | Keep. In whole lots at TWD 3.2m the best five make 18.1, the pick 33.6 |
| Quarter Opener (2021 on) | 16.4 / 0.99 / 16.9 | six versions of the first part 18.0 / 1.24 / 22.8; all 24: -2.3 | t 0.3 and -3.0 | 9.8, 11.8 | Keep. In 2010-20 the six made 5.4 against 8.1 (t -2.0) |
| Big Money Lean (main accounts, July 2024 on, not in the mission) | best 20 each half year 54.2 / 1.74 / 24.0 | all 243: 52.3 / 1.86 / 18.7 | -2.0, t -0.5 | 31.0, 34.9 | Keep. Inside both lean accounts in one the 20 are ahead: 69.2 / 2.78 against 59.0 / 2.65 (t 1.6) |
| IDX picks, four learned scores (2013 on) | two refits: +3.93% a pick, 53.5% up | twelve refits: +3.98%, 53.6% up | nothing | +2.48, +2.52 | Return no better. Six refits hold the same three names 87% of the time, two refits 80%: use six if the list should jump less |

The refit figures are averages over separate groups of refits: 20 sessions, after costs. Adding last year's and the year before's forests makes it worse (+3.73, +3.66%). As an account, the New Three made 16.3% a year with two refits and 16.7% with twelve; other pairs of refits gave 15.5 and 16.9.

## 2. When to average (`skill.py`)
Rank correlation, over the versions of a book, between the Sharpe known in January and the Sharpe of the year that follows:
| January knows something: pick | | January does not: averaging costs nothing | |
|---|---|---|---|
| Taiwan on publication day | +0.37, t 3.1 | Miner All | -0.19, t -1.3 |
| Quarter Opener | +0.34, t 3.7 | Calm in Bulls inside the bull gate | -0.17, t -1.0 |
| Calm in Bulls, which gate | +0.32, t 1.5 | Unlock Short | -0.04, t -0.4 |
| Taiwan Sales, two boards | +0.21, t 1.7; +0.14, t 1.8 | Crowd Clock, Auction Clock | +0.07, t 1.0; +0.11, t 1.3 |
| Flow Machine, trend book on top or not | +0.44, t 1.4 | Small Coin Carry (weak) | +0.16, t 1.3 |

So: average over settings that are alike (days, bands, places). Never average over the choice that carries the edge (the score, the gate, the part of the quarter).

## 3. The two switches and the maybe
**Flow Machine.** The trend book stays on top; the account holds half the layer "trend" and half "trend + 15% volatility target". They are the two best by the same past Sharpe in every January from 2022 to 2027.
By year: 10, 39, 47, 56, 28%, against 5, 35, 43, 48, 30%. **Read it soberly:** each layer held alone made 36.3 and 35.0. The pick changed between them and took the worse one each time.
The average earns what either layer earns; what is gained is that January can no longer choose wrong. Expect the lower fall, not three more points. Block bootstrap of the gain: +0.8 to +4.9 points a year.
**Small Coin Carry.** Same ranking as now (mean return over bills on all earlier years), five versions, a fifth of the account each. By year from 2021: 47, 2, 11, 24, 15, 12%, against 47, 1, 10, 23, 12, 7%.
Best 3, 5 and 10 made 17.2, 17.7 and 17.6, all with t 2.8 or more. Twelve random sets of six made 15.2 to 16.6 (middle 15.9): the ranking gives the return, the average the steadiness. Range of the gain +0.8 to +2.3. A day late 17.5 against 15.8. Without 2021 12.6 a year; bills paid 3.5.
**Miner All.** Three holdings lists instead of one, 90 orders a day against 103. A day late 20.3 against 17.7. Nearly all of the gain is 2024 (51 against 37%). Bootstrap -0.9 to +4.9. "5 days" was my choice after seeing the table; all 14 settings give the same without a choice, but cost more to trade.

## 4. The whole account
With round 22's portfolio rules (`adds.py`), as a seventh book beside the six: Flow Machine -1.7 points of planned growth, averaged -1.5; Miner All -2.1, -2.0; Small Coin Carry -3.0, -3.0; Unlock Short -3.6, -2.7. **None belongs in the main account in either form.**
Inside such an account the averaged form earns 0.1 (Flow Machine, t 0.8), 0.4 (Carry, t 3.5) and 0.3 (Miner, t 1.1) points a year more than the live one. The switches make the paper books more honest, not the plan richer.

## 5. Sameness
Each is the book it replaces: Flow Machine 0.99 (and 0.94 with Flow Book v2), Carry 0.94, Miner All 0.98. Round 22 had measured all 80 Unlock versions (16.0 / 1.19); one account gives the same 16.2 / 1.20.

## 6. What could break it
- The gain is measured against five or six January picks: few independent choices, whatever the number of days.
- Flow Machine data end 30 November 2026, Miner All 21 December, Carry 20 December.
- 178 rows in `trials.csv`, besides about 500 random sets for the luck checks and 12 refits of each January.
- Carry: December 2026 was the worst month of both forms (worst day 3 December: -3.7 and -4.0%). Its shorts share one wallet an exchange, tested on all versions together.
- Memecoin costs in Flow Machine and Miner All are the old 0.15% a side. Round 22 found that 1% takes 4 points from both; it hits both forms alike.

## 7. Rebuild
`common.py` figures. One script a book: `flow.py`, `flow2.py`, `carry.py`, `carry2.py`, `picks27.py`, `miner.py`, `miner2.py`, `unlock.py` to `unlock3.py`, `calm.py` to `calm3.py`, `auction.py`, `crowd.py`, `taiwan.py`, `publication.py`, `quarter.py`; `refit_train.py`, `refit_judge.py`; `lean.py`, `lean2.py`, `lean3.py`; `carry3.py`; `skill.py`, `adds.py`, `weekly.py`.
Logs in `data/`, unclaimed and live-form returns in `data/extra/`. Every feed is the one the live book already reads; no new source is needed.
2027 picks: Flow Machine trend + trend with target. Carry (days, places, hold, leave, swap): (7,10,20,0.5,yes), (14,10,20,0.5,yes), (7,10,20,0,yes), (14,10,10,0.5,yes), (14,10,20,0,yes).
