# Review of filing_drift_2: Filing Drift at the first auction (2026-12-24)

**Verdict: both HOLD. The book earns about 27% a year in the data. That the faster fill adds 5 points is not proven: my own rebuild gives 2.**
It is the paper book we already have with a better fill. Change that book's fill; do not add a second book.

| 2016 to 21 Dec 2026, after costs | A year | Sharpe | Worst fall | 16 17 18 19 20 21 22 23 24 25 26 |
|---|---|---|---|---|
| Plain, lab's claim | 27.5% | 1.77 | 33% | 47 27 13 8 -7 9 34 43 39 50 54 |
| Plain, my blind rebuild | 29.0% | 2.15 | 23% | 50 36 2 21 -5 9 22 54 66 32 52 |
| **Plain, lab's scores repaired** (`returns_fast_corrected.csv`) | **26.9%** | **1.75** | **32%** | 43 27 13 8 -7 11 34 42 39 50 48 |
| Hedged, lab's claim | 26.9% | 2.24 | 8% | 30 27 12 9 5 11 43 29 40 43 55 |
| Hedged, my blind rebuild | 24.8% | 2.26 | 9% | 33 33 0 13 2 9 13 39 59 31 55 |
| **Hedged, repaired** (`returns_fast_hedged_corrected.csv`) | **27.0%** | **2.22** | **8%** | 28 28 12 9 5 18 43 29 40 43 51 |
| Round 20's fill, same repairs | 20.1% | 1.32 | 39% | 33 23 -10 3 56 -5 14 26 24 51 24 |
| IWM / SPY | 9.6% / 14.2% | 0.52 / 0.83 | 41% / 34% | |

## How I checked
I had read the lab's report. The clock, fills, simulator, hedge and yearly choice were written before I opened its code. Account facts, the price-feature block, trees and ridge come from the
round 20 reviewer's blind rebuild (not the lab), refitted here on the new fills. Lab's scores in my simulator give 27.2% and 0.997 correlation with its file.

## Faults
1. **2026 has no reports after 30 September.** The lab's book sits in cash from late October, although the claim says "to 21 December". Round 20's review found the same fault.
   With October to December added (round 20's live scores), 2026 makes 48%, not 54%.
2. **Stale rows.** Yahoo rows without volume repeat yesterday's price. I do not buy on them. Hardly any effect.
3. **Small leak, no visible effect.** For reports bought the same day, the spread, insider purchases and account facts are as of the evening after. Those picks earn less (3.9% over IWM, 979 picks)
   than evening reports, which cannot leak (5.1%, 1,872 picks). My rebuild has no such leak in prices, spread or insider facts.

## The gain from the faster fill
- Lab +5.5 points a year; with my repairs still +5.5, but t 1.8 on days and 1.4 on months. My scores: +2.1 points, t 0.9 (29.0% against 26.0%).
- 2020 is the price: -7% against +56% with the old fill.

## The opening price decides it
| Fill in the repaired book | A year |
|---|---|
| Open, one half-spread | 26.9% |
| Open, two half-spreads | 23.8% |
| Open, three half-spreads | 20.5% (gain gone) |
| Average of the day's open, high, low and close | 23.4% |
| Halfway between open and high | 15.5% |
| First close, no opening order | 25.0% |
| One session late, at the close | 18.7% |

2x costs everywhere: 19.3% (Sharpe 1.30, worst fall 40%); my rebuild 21.3%.

## What I tried to break and could not
- **Clock:** 39 of 39 sampled picks have the same acceptance time at data.sec.gov. No reports between midnight and 6:00, the same pattern in summer and winter time.
- **Opening prices:** 2,194 opens of picks all lie inside the day's range; 7 look wrong, and dropping them gives 26.7%.
- **Dead names:** in the data. Yahoo names only gives 29.1%, so they do not flatter it.
- **A few trades:** without the 10 best trades 22.8%, without the 20 best 20.3%. Without the best year 24.8%.
- **Market exposure:** 35% invested on average, beta to IWM 0.36, extra return 18% a year (t 5.2). Hedged: beta 0.15 to IWM and -0.09 to SPY, 22% (t 6.6).
- **Choice of hedge:** all ten hedged versions give 22 to 28% with Sharpe 1.96 to 2.34 and falls of 8 to 23%. So the hedge is not luck, but the 8% is the good end. Resampled, 1 in 20 is worse than 14%, before regime changes. Expect 10 to 20%.

## Limits
- **Size:** the median pick trades $577,000 a day, a quarter under $176,000. Names over $1m a day only: 18.6%.
- **Untouched season (October to December 2026):** lab's picks +2.3% over IWM (23 picks, t 0.4), mine +6.3% (15 picks, t 1.1). Too few to judge.
- The model recipe was chosen in round 20 on these same years.
- **NOT CHECKED:** real opening-auction prices and spreads (Yahoo's open is the first trade of the day), whether IWM could be borrowed at 0.3%, the earnings-release study, the going-concern list, the 150 random pickers.

## What to do
Give the existing book the first auction, and record the real opening quote of every fill. If the open costs more than about three half-spreads, use the first close instead (25.0%).

Files: `ev.py`, `mod.py`, `book.py`, `run1.py` (blind rebuild), `attack.py`, `attack2.py`, `base.py`, `last.py`; outputs in `data/*.txt`.
