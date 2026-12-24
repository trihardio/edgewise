# Review of nasdaq_small: Overlooked Results (hedged with IWM)

**Verdict: WEAKER.** The edge is real, but the claim mostly buys companies already known to be alive in 2024. With the companies that died put back, the hedged book makes about 10 to 11% a year, not 14.2%.

| 4 Jan 2016 to 21 Dec 2026, 1x, after costs | plain | hedged | hedged Sharpe | hedged fall | hedged 2016 to 2026 |
|---|---|---|---|---|---|
| The claim | 17.9% | 14.2% | 1.43 | 15% | 0 12 16 10 20 9 16 31 28 7 10 |
| Blind rebuild, same prices, own 14 facts | 16.5% | 13.1% | 1.22 | 12% | -9 8 21 10 17 14 19 25 20 7 17 |
| The lab's jumps and scores in my book, no signal R | 16.3% | 12.9% | 1.38 | 12% | 0 10 10 13 14 21 10 26 27 3 10 |
| **Repaired: dead companies in, ranked on the lab's facts** | **13.5%** | **10.8%** | **1.32** | **10%** | -6 22 -1 5 8 15 14 25 27 5 9 |
| Repaired, dead weighted to their true share (10 draws) | 13.5% | 10.0% | 1.15 | 16% | |
| Repaired, ranked on price and volume (the "simplest version") | 15.3% | 9.7% | 0.98 | 15% | -12 7 12 7 10 17 20 5 21 14 10 |
| Repaired, ranked on closing prices only | 12.6% | 5.2% | 0.47 | 18% | -16 12 13 2 16 1 4 14 27 -5 -5 |

I tried three rankings on the repaired table. The saved returns use the one closest to the lab's rule, which is also the best of the three.

## The fault: the companies that died are mostly missing
- Yahoo-priced companies in the table never stop trading before 2024. That copy holds only names that were still alive then. Everything that died earlier is priced from SEC fails-to-deliver prints.
- Those prints exist on under half of the days. A release is dropped when its jump day has no print. The lab does this, and so did my blind rebuild.
- In 2016-23 the SEC-priced companies are 33% of all releases in the band, 16% of those with a print on the day, and about 8% of the lab's purchases. Its ranking also puts them low: 22% score above 0.7, against 39% of Yahoo names. One of its facts is the share of days with a print.
- Jumps over 5% in 2013-23, against IWM after 21 / 42 / 63 sessions: Yahoo names +2.6 / +4.0 / +4.3%, SEC-priced names +1.0 / +0.6 / -0.5%.
- Control: Yahoo names seen through the same patchy prints earn +1.8 / +2.3 / +2.4%. So part of the gap is noise, and the rest is real.
- Repair: the jump runs from the last print before the release (up to 5 sessions) to the first one after it (up to 3). Buy at the next print, sell at the first print after the holding time, and leave out the fact that shows the price source.
- The repair still sees only about half of the dead companies' releases. That is why the weighted line stands beside it.

## What held
- **The idea, in years the lab did not look at (2005 to November 2009).** Jumps over 5% at $40-150m beat other releases of the same quarter and size by 2.6% in 21 sessions (t 3.0, 352 cases) and 5.2% in 63 (t 3.0). At $150-300m only +0.8% (t 1.2). These are companies still alive in December 2009, so only the comparison counts, not the level.
- **Luck, on the repaired book, 15 runs each, hedged.** Shuffled ranks: mean 3.6%, best 8.0%. Random releases: mean -3.1%, best 4.4%.
- **Not market exposure.** The lab's hedged file has betas of 0.02 to IWM and -0.10 to SPY. The repaired hedged book makes 8.2% a year over bills (t 3.4).
- **Future data.** Training windows are closed, share counts go by filing date, and spread medians come from the past. I found no leak in the ranking apart from the price source.
- **Arithmetic.** The lab's file follows from its own grid (correlation 1.000).
- **Prices.** 1,748 Yahoo purchases checked against raw closes; 1,426 of them also against SEC prints. No false winner found.
- **Signal R adds nothing**, as the lab says: 14.1% hedged without it, on its own grid.
- **Not picked from a lucky corner.** All 72 repaired versions are positive (2.1 to 16.4% hedged, median 9.4%).

## What is thinner than claimed
- 2x costs: 10.5% plain, 5.0% hedged (claim 12.0 / 8.6%). One session later: 12.6 / 7.8%. Without 2023: 11.6 / 9.4%.
- Yahoo names that trade $1m or more a day: 4.6% plain, 3.3% hedged, against 2.3% for bills. The edge is only in thin stocks. A $5,000 order was over 2% of the day's trading in 11% of the purchases.
- 2025 and 2026, when the table also holds the companies that ended: 6.8% a year hedged, bills 4.0%.
- Even- and odd-numbered companies: 5.1 and 7.8% hedged.
- 2,075 purchases on 727 days: 53% win, mean +4.2%, median +0.9%. Dead companies: 247 purchases, -3.4% each. Without the best 30 the sum falls from 87 to 55.
- Green (repaired, hedged): 53% of days, 58% of weeks, 61% of months.

## For the lead
- By the brief's own tiers it still passes: it beats both luck checks and bills, and stays positive at 2x costs and without 2023. Expect about 10% a year hedged, not 14%.
- Sameness of the repaired files: hedged 0.17 a day with the closest long file (fast_hedged of round 21), plain 0.55 with Filing Drift. Different.
- **The same table feeds other US stock books of rounds 19 to 22.** Any rule that needs a price on one exact day loses dead companies in the same way. I did not check those books here.

## Not checked
- Real quotes. Spreads are estimates from daily bars, in the lab's work and in mine.
- A second price source for the dead companies. I had none on disk.
- The guidance phrase search (signal R), the do-not-hold list, and whether the app may use SEC full-text search.

## How it was done
The task said earlier work was in this folder. The folder did not exist, so all of this is new. I read the lab's report and notes first, fixed my design, and opened its code only after the blind run.
Order: `build.py`, `run1.py` (blind), `fresh.py`, `run2.py`, `run3.py`, `run4.py`, `build2.py`, `run5.py`, `run6.py`, `run7.py audit|weight|shuffle|random`, `last.py`. Outputs are in `data/*.txt`.
Corrected daily returns: `returns_overlooked_results_hedged_corrected.csv`, `returns_overlooked_results_corrected.csv`.
