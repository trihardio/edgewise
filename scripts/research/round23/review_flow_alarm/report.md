# Review of flow_alarm: Fall Alarm, 1.25 swings, money to bills (25 December 2026)

## Verdict: WEAKER
**The arithmetic rebuilds. The gain is smaller than it reads, because the table compares with never stopping, and every account already has a stop. Against that stop the alarm plans 0.3 to 0.9 points more a year with coins at 1x. On the real days it costs 1.1 to 1.3 points. It is insurance, and its keep rule cannot tell whether it works.**

My code was written before I opened the lab's. I read its report and notes first, so I knew its numbers. I took book returns, weights and plans from round 22's shared simulator.

## Real days, January 2022 to November 2026, coins 1x
| | A year | Sharpe | Worst fall | At 2x costs | Gain at equal swings |
|---|---|---|---|---|---|
| Lab, without / with | 43.3 / 40.7% | 4.15 / 4.04 | 8.1 / 8.7% | 35.1 / 30.6% | -0.9 (t -1.0) |
| Mine, without / with | 44.4 / 41.6% | 4.12 / 3.99 | 8.6 / 9.7% | 36.0 / 32.6% | -1.1 (t -1.3) |
| **Mine, acting a day later and paying to move the money** | **41.2%** | **3.97** | **9.8%** | **32.2%** | **-1.3 (t -1.4)** |

- By year, last row: +12 +27 +34 +105 +41. Without the alarm: +19 +29 +34 +111 +41. Coins 2x: 61.1 to 57.7% a year, -1.6 at equal swings (t -1.7).
- The gap to the lab (2025: +99 against +111 without the alarm) is a different account: the lab resets every book to its weight each day, I let the three places drift until January.
- The alarm made the worst fall deeper on these days. It stopped the Vote Book once, Neural Three twice and Engine A once. Three or four events decide the result.
- With the frozen swings of `pass_drop.csv`, which were set today and so look ahead, the cost is 0.5 points and the stopped days differ. The result depends on which swing is used.

## Planned paths with dying books: points a year at the same bad-case fall, coins 1x / 2x
| Deaths a year | none | 10% | 20% | 30% |
|---|---|---|---|---|
| Lab, against never stopping | +0.1 / 0.0 | +1.4 / +1.6 | +2.2 / +2.6 | +2.6 / +3.3 |
| **Mine, against never stopping** | **+0.1 / -0.4** | **+1.2 / +1.3** | **+2.0 / +2.7** | **+2.4 / +3.2** |
| Mine, the same stops from other paths | -1.1 / -1.8 | -0.5 / -1.0 | +0.1 / 0.0 | +0.7 / +0.7 |
| **Mine, against today's stop** | **+0.9 / +1.8** | **+0.6 / +1.4** | **+0.5 / +1.0** | **+0.3 / +0.7** |
| the same, when both also obey the check dates of 2027 | +0.5 / +1.1 | +0.4 / +0.7 | +0.4 / +0.6 | +0.2 / +0.4 |

- Seeds differ by up to 0.4 in the second row and 0.2 in the fourth. Three seeds, 4,000 paths each.
- **Plain growth, coins 1x:** without deaths the alarm lowers the plan from 13.1 to 12.0% a year, at 10% deaths from 10.0 to 9.8%. It raises growth only from about 12% deaths a year. The rest of its gain is a smaller fall.
- When stock books that die still earn bills less their costs, the gain at 1x is +0.9 / +1.6 / +1.9 (10 / 20 / 30%).
- When books lose only half their edge, it is +0.4 to +0.6.
- **A fault in the lab's paths:** the coin crash day hits the account but not the paper returns the alarm reads, so the alarm never reacts to a crash. Repaired in mine. It moves the result by 0.2 at most.
- My figure for today's stop at 1x is lower than the lab's (-0.9 against +0.3 without deaths). I used the levels now in `pass_drop.csv`; the lab uses 1.25 x the worst fall in its panel. On the lab's own table the alarm adds nothing over today's stop at 1x (-0.2 to +0.2).

## What the claim should say more clearly
- **Sound books get stopped often.** At their planned return and with crash days, the share stopped within a year is Flow 21%, Lean 33%, Vote Book 28%, Neural Three 23%, Engine A 17%, Filing Drift 1%. On Flow's own days since 2022 it is 4% without a crash day and 12% with them, against the lab's 8 to 9%.
- **The keep rule is close to a coin toss.** In the six-book paths, three or more books are stopped by 31 December 2027 in 17 to 22% of cases. The keep rule then says "keep" in 39% when no book ever dies and in 45% at 20% deaths. The drop rule says "drop" in 55% and 48%. I did not run it for all the paper accounts.
- **A finished stop always looks like a mistake.** The money returns only after the book has gained at least half the line, so only books that are still out can speak for the alarm.
- In round 22's panel 80 of 120 books (several are versions of one another) were stopped at some time, and 94% of them earned more than bills while out. They are survivors, so this shows the cost of the alarm, not its use.
- A dead Flow Book is out after about 380 days on planned paths. On real days with the edge taken out it is 316 days with 14% lost, and a quarter of those deaths were never seen by November 2026. The lab says 332 days and 10%.

## Correct as claimed
- `alarm.py` gives the same state as my own function in 1,200 random checks. It uses only returns up to the day before.
- The lab's yearly swings borrow later days for a book's first year (`bfill` in `s11.py`). Mine do not, and the result is the same.
- Bills are better than spreading the money: not rebuilt.

## For the lead
Worth wiring only as a replacement for the permanent stop, because it lets a stopped book come back. Do not add it to the plan as extra return. Judge it by plan, not by the 31 December 2027 rule.

## Not checked
The shuffled-signal Flow Book, the other five kinds of alarm, the 68-account table, today's readings, and `same.py`.

Code: `prep.py` (inputs), `rule.py`, `real.py`, `planned.py`, `today.py`, `attacks.py`, `last.py`, `books.py`, `flow.py`. In `planned.py`, `attacks.py` and `last.py` today's stop reads the running sum, which is wrong; `today.py` has the right one.
Returns: `returns_fall_alarm_corrected.csv` (a day later, moving costs paid), `returns_without_alarm_rebuilt.csv`.
