# Review us_dead: three US books with the dead companies put back (25 December 2026)

**Verdict: Filing Drift is flattered by about 4 points a year (3 to 5.5), fresh or not. It stays a good book. Insider Scorecard is not flattered over 2013-26; its evening figure for 2024-26 falls from 14.7 to about 11%.**

| After costs, one simulator (`review_us_books_2`) | old: a year, Sharpe (over bills), fall | **dead in** | by year, dead in | true share | harsh bound |
|---|---|---|---|---|---|
| Filing Drift as on paper, plain, 2016-26 | 26.4%, 1.72 (1.56), 33% | **22.6%, 1.64 (1.46), 35%** | 49 26 10 3 -3 10 27 37 30 41 28 | 21.3% | 21.1% |
| the same, hedged with IWM | 26.2%, 2.17 (1.96), 8% | **21.8%, 2.09 (1.85), 9%** | 30 26 9 5 10 11 34 26 29 34 30 | 20.5% | 20.0% |
| Fresh news only, plain | 31.8%, 2.08 (1.91), 25% | **28.3%, 2.26 (2.06), 12%** | 49 26 32 9 3 0 26 44 44 59 32 | 26.4% | 25.9% |
| **Fresh news only, hedged** | 29.9%, 2.47 (2.25), 8% | **25.7%, 2.45 (2.21), 8%** | 30 26 30 11 4 3 29 33 41 49 35 | 23.7% | 22.8% |
| Insider Scorecard at the opening, 2013-26 | 10.7%, 0.65 (0.55), 40% | **9.8%, 0.59 (0.49), 41%** | 27 14 -17 26 12 -22 77 33 4 -14 39 -1 15 -17 | 9.8% | 9.5% |
| Insider Scorecard in the evening, Jan 2024 to Mar 2026 | 14.7%, 0.85 (0.60), 21% | **11.0%, 0.68 (0.43), 22%** | 4 18 3 | not run | not run |

- **One fit is luck, so I made three of each.** Averages of three ordinary fits, old and dead in: as on paper 27.0 and 21.8%, hedged 26.6 and 21.6%, fresh 31.2 and 26.7%, fresh hedged 29.5 (28.4 to 30.1) and 24.0% (22.8 to 25.9). The table shows one fit with all nine seeds; its daily returns are the saved ones.
- On the same days the gap is -3.0 to -3.7 points a year, t -1.3 to -1.9: likely, not proven. The gain from "fresh news only" survives: +3.1 points hedged (t 2.1).
- At 2x costs, dead in: 17.4 / 13.9% as on paper, 24.2 / 19.7% fresh, -10.2% Insider Scorecard.
- Independent support: round 21's reviewer had built a blind model on a table that already held 70 to 99% of the dead companies' reports. In this simulator it makes 25.7% fresh hedged and 23.5% hedged.

## What was wrong
1. **Reports dropped before scoring.** The table keeps a report only when a price was printed on the filing day. SEC fails-to-deliver prints, the only source for companies that died before 2024, exist on under half of the days.
   Companies that later died file 50% of the reports in the band ($50m to 2bn) in 2016, 35% in 2020, 19% in 2024. The old table kept 54, 51 and 79% of those; the new one can buy 90, 75 and 80% (every year in `data/funnel.txt`).
2. **One model input shows the price source.** `m_turn` (volume over value) is empty for every SEC-priced company, so alone it separates them from the rest without error. It did not push them down: 3.1% of dead and 2.7% of living reports score over 0.98 in 2016. I took it out, with the last day's move.
3. **Training on fills nobody could get.** 13% of the SEC-priced results used for training are off by over a point (Yahoo names 0.3%), because they start from an old price. Correcting that costs 3.4 of the 5.5 points (fresh hedged, three fits); putting the dead back and removing the two facts costs 2.1.
- **How the dead do.** Reports over 0.98 at $50-300m, 2014-23, over IWM in 21 sessions: living +7.1%, ended since 2024 +3.7%, dead with full prices +3.0%, dead with SEC prints only +10.3% (27 cases). Dead companies are a third of the purchases and earn +3.6 to 3.9% each after costs, living ones +8 to 10%.
- **Insider Scorecard** held 83% of the dead companies' purchases already (its rule "a price on 30% of the last 60 days" dropped the rest). Dead ones score at least as high as living ones (over 0.90: 17% against 13% in 2016) and earn less. No input gives the source away.
  Twelve refits on part of the companies: 8.2% old, 8.7% dead in. For 2024-26 at the opening 10.9 against 7.6%, lower in 11 of 12. That drop comes from the new scores, not from dead purchases (46 of 774 picks).

## Against earlier reviewers
- Round 19 found no missing dead companies in Insider Scorecard. A sixth of their events was missing; it does not change the long result.
- Round 20: SEC-priced and Yahoo picks earn the same. True for the picks it could see; with more of the dead in, they earn about half.
- Round 21: "Yahoo names only gives 29.1%, so they do not flatter it". That tested the dead already in the table, not the missing ones. In my new table (one fit) Yahoo names only make 26.8% hedged and 29.2% fresh hedged, with the dead 21.4 and 25.9%.

## How the dead were put back
As in `review_nasdaq_small`: last print up to 5 sessions before, first print up to 3 after, sold at the first print after the holding time, no input that shows the source. I deviate in three ways.
- **A second price source.** Four old public snapshots of US daily prices (November 2017, March 2018, April 2020, December 2022) hold companies that were alive then and died later. A series counts only if it moves with the SEC prints (median agreement 99.9%). Days with a price for SEC-priced companies in the band: 46 to 89% in 2016, 39 to 61% in 2020, unchanged from 2023.
- **True share:** reports still without a price are added as copies of priced dead ones of the same year (0.1 to 0.3 per priced one).
- **Harsh bound:** the priced dead picks made money, so their average is no punishment. Missing Filing Drift picks get -4.1% in 21 sessions instead, the average of all reports with SEC prints only; missing insider picks get the average of such picks (-0.06% a session). If every missing insider purchase lost 5%, that book would make 3.8%.
- Checks: my old table equals the lab's on all 98 facts and gives 29.9% with the paper score; the evening figure reproduces 14.7%. The same dead reports earn -0.04% through snapshots and 0.00% through SEC prints alone, so patchy prints do not bias the average. One fake loss (a 7-for-1 split) was removed. Without their five best, dead picks still beat IWM by 2.1%.

## What the data cannot answer
- Dead companies' prices from 2023 on, and for 10 to 25% of their reports in earlier years. Their spreads where only SEC prints exist (size median used; drawing them from living companies costs 0.3 points fresh hedged, 0.7 as on paper hedged).
- Evening prices of dead companies: they were bought at the opening. The harsh bound was not run for the evening version; at the opening it costs 0.6 points in that window.
- Real opening-auction prices, for dead and living alike. October to December 2026 keeps the live scores. Issuers outside round 19's table have no price at all.

## For the lead
- **Plan the live accounts lower:** Filing Drift 22% (not 26), fresh hedged 24% (not 30), Insider Scorecard at most 10% with falls of 40%, in the evening 11% (not 15).
- At the next model refit (31 March 2027) train Filing Drift on the repaired table without `m_turn`. `build.py` and `fit.py` do it.
- The snapshots (2.5 GB, `data/ext/`, not in git) can repair Overlooked Results and any other book on this table. The terms of two of them are unclear: research use only, do not publish them.

Files: `look2.py`, `snap.py`, `panel2.py`, `build.py`, `fit.py`, `funnel.py`, `leak.py`, `run.py`, `seeds.py`, `audit.py`, `rv.py`, `ins_build.py`, `ins_run.py`, `ins_eve.py`, `ins_more.py`, `ins_refit.py`, `last.py`; outputs in `data/*.txt`; every fit in `trials.csv`.
Returns: `returns_filing_drift_{paper,paper_hedged,fresh,fresh_hedged}_dead_in.csv`, `returns_insider_{paper,evening}_dead_in.csv`.
