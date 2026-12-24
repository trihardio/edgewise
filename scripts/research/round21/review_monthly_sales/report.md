# Review of lab monthly_sales: tw_sales_publication

**Verdict: HOLDS.** The lab's code with its faults repaired gives 33.7% a year, Sharpe 1.57, worst fall 30% (lab: 33.4%, 1.53, 34%). My own rebuild gives 40.1%, 1.42, 37%.
Plan on the repaired series, and on less than that live. What does not stand firm is the size of the gain over round 20's two books (see below).

| 2015-2026, whole lots, NT$3.2m | Return / Sharpe / worst fall | By year, 2015 to 2026 |
|---|---|---|
| Lab | 33.3 / 1.53 / 34 | 27 29 36 3 40 44 77 8 113 29 -5 34 |
| Lab's code, faults repaired (the corrected file) | 33.7 / 1.57 / 30 | 26 25 37 2 41 47 79 6 111 29 -1 39 |
| My own rebuild, own yearly choices | 40.1 / 1.42 / 37 | 19 25 36 3 43 90 68 11 74 22 5 139 |
| My rebuild without one stock (7610, up 17-fold in 2025-26) | 35.9 / 1.31 / 37 | 19 25 36 3 43 90 68 11 74 22 6 67 |
| My engine with the lab's weights and choices | 36.4 / 1.55 / 36 | 29 19 44 1 44 40 77 2 100 35 8 72 |

`build.py` and `sim.py` were written from the rule before I opened the lab's code. One thing changed afterwards: my first run let the account grow from NT$3.2m (45.6%, 1.43, 41%), which ends with
orders far too big for these stocks. The lab sizes every day as if the account held NT$3.2m; I took that over. Shared inputs, not downloaded again: the lab's notice archive and daily price files, and
round 20's exchange and sales tables.

## Why mine differs
My weights learn from 2013 on, the lab's from the main board's earlier years too; they correlate 0.46 (2014) to 0.81 (2026). I freeze a score on its publication day; the lab ranks again as others publish. With the lab's
weights and choices my engine correlates 0.94 with the repaired series. The rest of my extra return is mostly 7610 in 2026.

## Faults found in the lab's code (small, `fixlab.py`)
Each line repairs one fault; the lab's 33.4 / 1.53 / 34 is the start.
| Fault | Repaired alone |
|---|---|
| Lot size and tick use a price already adjusted for later share splits. 49% of liquid name-months in 2013 and 10% in 2025 are off by more than 5% | 33.4 / 1.52 / 33 |
| Sales stamped after the monthly entry day were bought on that day, before they were out (84 name-months, 53 of them in 2023) | 32.8 / 1.52 / 34 |
| Orders filled on bars that did not move at all (halted or stale), 3-7% of bars | 33.9 / 1.57 / 31 |
| All three | 33.7 / 1.57 / 30 |

## What I attacked (repaired series unless stated)
- **Costs:** 2x costs 27.4% / 1.31 / 33%. Fills 0.5% worse 26.7% / 1.29 / 33%. Mine: 29.9% / 1.12 and 29.1% / 1.10.
- **The opening price:** filled at the same day's close instead, 28.7% / 1.35 / 33%. The return leans on the open, but survives without it.
- **Notice moments:** in 2013-2015 about 2,300 of 247,000 notices carry a moment that does not fit their number in the archive. Without any early buying before 2016: 35.5% / 1.58. One such notice exists after 2015.
- **Prices:** monthly growth in the daily files is within 3% of the exchange's in 99.3% or more of name-months every year, with no lean.
- **Dead names:** 159 are in from FinMind, booked at -30%. 2-9% of liquid names have no sales facts and cannot be bought.
- **Year of choice:** choosing on whole-lot books instead of fractional ones gives 32.9% / 1.52. The 84 fixed versions run from 14% to 44%, median 27.0% / 1.29.
- **Luck:** 30 books with random scores and the same rules made 3.3% a year on average, 10.8% at best, against 48.9% for the same version in my engine.
- **Facts chosen this week:** round 20's scores alone, bought on publication, make 31.9% / 1.25 in my engine (all 84: 40.1% / 1.42). Most of the return does not need the new facts.
- **Best year and best months:** without 2023 25.7% / 1.36 (that year counted as cash gone; the lab's 27.7% leaves the days out of the clock). Without the six best months 22.5% a year.
- **Market:** daily beta to 0050 is 0.57 (0.63 on monthly sums), not 0.98 as the lab's report says. Return beyond that beta 20% a year, t 4.3. 0050 with dividends at the book's swings: 17.9%.

## What to know before paper
- **The gain over round 20's books is not certain.** Repaired series: 11.0 points a year at equal swings, t 3.1, 8.8 without the best year. My rebuild: 7.1 points, t 1.8, and 0.6 without 2026. The part that comes from
  buying on publication is steadier: 4.6 points on average, 82 of 84 versions ahead (lab 3.9, 84 of 84).
- **It has lost to the index since 2024:** 74% against 178% for 0050 with dividends (the lab wrote 157%).
- Same bet as round 20: daily correlation 0.81 and 0.85. One risk budget for all three.
- For January 2027 my list shares 14 of its 20 names with the lab's.

## Not checked
Whether the live sales file fills day by day, stocks under trading restrictions, size of the opening auction, whether an Indonesian resident can trade both boards, the lab's 1.5x numbers, its NT$200m floor,
and its count of trades.

Versions run: 84 on publication day and 84 monthly in my engine (twice, growing and fixed account), 6 repairs of the lab's 84. None was picked to improve the result.

Files: `returns_tw_sales_publication_corrected.csv` (lab's code repaired), `returns_tw_sales_publication_own_rebuild.csv`; `build.py`, `sim.py` rebuild; `diag.py`, `fixlab.py` faults; `attack.py`, `gap.py`, `ids.py`, `last.py`.
