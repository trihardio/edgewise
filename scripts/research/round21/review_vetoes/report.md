# Review of lab vetoes (finished 24 December 2026, 12:43; 13 minutes over the 12:30 limit, attempt 8 after cut-offs)
All four return series rebuild. What the list adds is small. For Big Money Lean it rests on 2026.

| Book | Lab: % a year / Sharpe / worst fall | Rebuilt | Unchanged book | Gain by year, points (t) | Verdict |
|---|---|---|---|---|---|
| Big Money Lean | 52.2 / 1.94 / 17.0 | 52.0 / 1.93 / 16.9 | 48.4 / 1.85 / 17.1 | +0.2, +1.0, +6.0 (2.4; without 2026 0.6) | HOLDS; treat as moonshot, not WIN |
| Flow Book v2 | 51.4 / 2.74 / 7.0 | 51.8 / 2.76 / 6.7 | 49.4 / 2.68 / 6.9 | +1.8, +1.0, +1.9 (2.1; without 2026 1.5) | HOLDS |
| Winner Picker | 39.5 / 2.25 / 14.5 | 39.5 / 2.25 / 14.5 | 37.3 / 2.17 / 14.8 | +1.0, +0.9, +2.7 (3.1; without 2026 3.0) | HOLDS |
| Nine IDX books | 48.8 / 2.98 / 14.7 | 47.0 / 2.92 / 13.6 (own yearly choice), 48.8 (lab's choice) | 43.0 / 2.72 / 16.3 | see below (2.7) | HOLDS as moonshot |

## What is my own and what is not
Own: flags from raw files, the ban-and-refill step, the Jakarta yearly choice, all checks. Not own: base weights and trading simulators of the round 19 and 20 reviewers, reached
through the lab's loaders (Lean also ran through the round 20 simulator directly). The coin returns in the table use the lab's yearly picks.

## Coins (c1 to c8)
- Late flags: one or three days late gives the same result in all three books, so no use of the same day's close.
- Yearly choice with only the four lists that need borrow and unlock data: 60/10, 60/10, 30/5 instead of the lab's 60/10, borrow 200 + 30/10, 60/10. Lean 53.9, Flow 53.1, Picker 39.5.
- Random coins from the same book, same days: the yearly picks beat 97% (Lean), 97% (Flow), 98% (Picker) of 60 draws. Lean against coins of like age and swing: 95% of 200.
- 2x costs, book then with list: Lean 41.3 to 44.6, Flow 42.0 to 44.2, Picker 31.7 to 33.7.
- Coins hit by the yearly picks: 47, 68, 67. The lab's 55, 80 and 84 were not reproduced for that list. Without the best five coins: 49.4, 50.2, 38.1, so about +1 a year remains.
- OKX pages were saved by looking at negative funding. Keeping only days whose reason was already visible: 811 of 895 days over 100%; fixed list 53.2 / 52.9 / 39.3 against 54.1 / 53.1 / 39.3.
- Unlocks alone give Lean 52.7, Flow 51.6, Picker 39.2. Borrow alone does nothing for the Picker.
- These bases are higher than what earlier reviewers told Rassam to plan on. Use the gain (2 to 4 points a year), not the level.

## Jakarta (i1 to i8)
- Letters, board and MSCI flags match one for one. Director sales: 430 of the lab's 436 found. My first version added 52, all 2026; the ones read included gifts, repo closings and account moves (my error). 31 were
  sale-only filings the lab missed (21 HILL, 2 NSSS); adding them leaves the result at 48.8.
- The lab's index-change table stops before the 2026 changes: 16 joiners and 16 leavers of April to November 2026 are missing. Adding them: 28.4 instead of 28.3 in 2026. The live feed must include them.
- **One book in one year makes much of the gain.** Leaders five in 2026 goes from -0.4% to +139.7%. Lifting only IMPC's flags takes that to +29.5% and the pool from 48.8 to 46.7.
  With my yearly choice Leaders five gains 4 points instead and Neural three 55. That is path luck in a five-stock or three-stock book.
- Without Leaders five: 37.9 to 41.9 a year (t 2.4), 2026 +11.7 to +18.0.
- Same stocks, flags moved 3 to 18 months: average 43.9, 95% at 47.7, against 46.2 for my first flag set; beats 87% of 30. So part of it is the kind of stock, not the date. Not rerun with the repaired flags.
- One session late: unchanged (46.2 v 46.2, first flag set). 2x costs, book then with list: 34.4 to 39.9.
- Before 2026 the pool gains 2.0 a year (t 1.2, first flag set).

## Not checked
- Whether DefiLlama rewrote old schedules after first publication: today's files are used from the date each page first appeared.
- OKX loan rates of coins without a saved page (`c4_need.py` is written, not run). Live, more coins will be flagged than in this test.
- Bad price bars and dead names inside the older simulators: taken from the round 19 and 20 reviews.
- The coin menu's lists with team posts or the Binance watch list were not rebuilt.
- The menu itself came from facts seen in earlier rounds on the same years, so no year here is untouched.

Files: `returns_idx_nine_books_corrected.csv` is the lab's choice with repaired flags (48.8). `data/my_{lean,flow,picker}_picks.csv` are the coin rebuilds; Lean's dates there are one day earlier than the lab's.
