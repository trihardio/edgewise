# Review of idx_weak (round 23, 25 December 2026)

| Claim | Lab | Rebuilt | Verdict |
|---|---|---|---|
| Weak Quarter flag, three books in equal money, July 2019 on | 20.6 to 24.4% a year, Sharpe 1.85 to 2.15, fall 19.1 to 16.6, t 2.7 | **18.9 to 21.0%, 1.80 to 1.96, 17.4 to 17.6, t 1.4** | WEAKER |
| Recovery Leaders, 128 versions in one account, 2013 on | 16.4% a year, Sharpe 1.88, fall 12.5 | **15.7%, 1.88, 10.6** | HOLDS (but it earns less than the rule it replaces) |

## 1. Weak Quarter flag
**Mine:** the flag table from raw XBRL facts, upload times and the exchange's daily summary; the twins; sales of flagged holdings; the pooling. **Not mine:** the three trading simulators of the round 19 and 20 reviewers.
The lab's own numbers reproduce exactly with its list (Rescue 26.0 to 32.9, Events 30.7 to 32.9, Opener 15.4 to 18.7).

What changes them:
1. **Repaired price table.** The lab ran Rescue on the table that round 22 replaced. On the repaired one Rescue goes 21.4 to 24.9% (t 1.1) instead of 26.0 to 33.3%.
   Over all 144 Rescue versions the gain is 2.5 points a year on either table (t 1.4), and 68% of the versions gain. The 7 points were luck of the January picks.
2. **Wrong share counts.** The lab divides profit by earnings per share to get the shares; a report with a wrong unit then looks worthless. Of 1,542 lowest-fifth reports 140 are not in the lowest fifth with
   the exchange's share count, and 63 earned over 5% a year: AKRA, BBNI, JSMR, SMRA, SRTG, TINS, TUGU and others, mostly 2024 and 2025. 83 were missed. **The live flag must use the listed shares in the daily summary.** The Opener's gain drops from 3.3 to 2.1 points.
3. **"Sold at the next open" was never simulated in Events and Opener.** The harness only skips purchases there. With the sale, Events 30.7 to 32.1% (t 0.6). In the Opener no sale ever fell due.
4. **The 15 votes are one fixed rule:** 8 of 15 means lowest tenth for 60 sessions or lowest fifth for 40. The 30% cut can never decide. Writing it that way is simpler and gives the same list.
5. Only Rescue sells at Yahoo's open. Selling at the day's average price in 2020-24 changes its gain by nothing (included in the table above).

| Three books, repaired table | Before | With the flag | t |
|---|---|---|---|
| All years | 18.9% / 1.80 / 17.4 | 21.0% / 1.96 / 17.6 | 1.4 |
| Without 2022 | 21.2% / 1.95 | 22.4% / 2.03 | 0.7 |
| July 2019 to 2020 | 6.1% | 6.3% | 0.4 |
| 2x costs | 14.7% / 1.43 / 19.7 | 16.8% / 1.61 / 18.7 | 1.4 |
| On top of the live list, 2021 on | 24.7% / 2.10 / 15.8 | 26.0% / 2.20 / 16.5 | 0.8 |
| Old table, my flag | 20.4% / 1.83 / 19.2 | 23.8% / 2.06 / 18.2 | 2.2 |

Points gained by year, 2019 to 2026: -0.3, +0.6, +0.1, +6.6, -0.1, +2.5, +2.4, +1.2. Return with it: 0, 9, 45, 13, 11, 21, 83, -5%.
The Event Book holds nothing before 2022, so its third of the money is idle cash until then.

**What does hold:** the flag picks poor stocks.
- 100 twins lose 0.9 points on average; the real flag beats 99% of them on return and 94% on Sharpe.
- Flagged liquid stocks trailed the other liquid stocks in seven of eight calendar years (t -2.8; -2.5 one session later).
- Over 60 sessions the lowest fifth did 2 to 3 points worse than the average liquid stock, the rest 1.3 better. It failed for the lowest tenth in 2024 (+2.3) and 2025 (+3.2), and for the second tenth in 2026 (+1.9).
- Acting one session later leaves about three quarters of the gain. No future data found: reports count from the last upload.

Use it as a small help of about 1 to 2 points a year. It does not add to the Opener on top of the live list (23.6 to 21.6%).

## 2. Recovery Leaders, all versions
Own signals, voters and account from the repaired prices. First try 14.3% / 1.66 because I counted breadth over liquid stocks only; the rule says all traded stocks. With that, 15.7% / 1.88 / 10.6.
The lab's own wishes in my account make 17.2% / 1.96 / 11.3. The breadth definition alone is worth 1.4 points a year, so the live account must count every traded stock.

| 2013 to 21 Dec 2026 | A year | Sharpe (over bills) | Fall |
|---|---|---|---|
| Rule as written, ten slots, held | 18.8% | 1.44 (1.10) | 23.4 |
| Rule as written, topped up daily | 18.0% | 1.53 (1.15) | 20.6 |
| **All 128 in one account** | **15.7%** | **1.88 (1.35)** | **10.6** |
| All 128, 2x costs | 12.9% | 1.58 (1.04) | 11.3 |
| All 128, one session late | 15.6% | 1.85 (1.32) | 9.4 |
| All 128, Rp 1 bn | 15.6% | 1.87 (1.34) | 10.5 |
| Same wishes dealt to random liquid stocks (15) | 6.6%, best 7.2% | (0.65, best 0.80) | |

By year, 2013 to 2026: 3, 13, 4, 35, 3, 11, 9, 15, 56, -3, 24, 10, 50, 4%.

- **"Same return, half the fall" is half right.** The fall halves. The return is 2 to 3 points a year lower than the rule it replaces, and t at equal swings is 1.0 to 1.2 (1.7 with the lab's wishes), not 2.3.
- **Since 2022 the rule as written did better:** 28.7% against 15.7%, Sharpe over bills 1.48 against 1.30.
- What the averaging buys: a typical single version has Sharpe over bills 0.83 and a fall of 26%. The rule as written was one of the better ones (88th percentile), so its past flatters it.
- 20% invested; bills earn about 4 points of the 15.7. Without interest 11.8%. Without 2025 13.3%.
- Without its best ten stocks 9.0% (the rule as written 8.5%). No single name dominates: INAF, HRUM and ANTM lead.
- Not the same as any book on file (closest: Vote Book, 0.51 daily, 0.61 weekly).

## Not checked
The planned-growth figures for the six portfolio books, the nine-book table, Vote Book and Neural Three with the flag, the live idx.id feed, the Event Book on another price table (it uses the exchange's own files), win rate and average R.

## Files
`flag.py` (flag), `books1.py` (three books), `check1.py` and `last1.py` (pool, twins, forward returns), `recov.py`, `gap2.py`, `last2.py` (claim 2), `cmp.py`. Outputs in `data/o_*.txt`.
Corrected returns: `returns_three_books_flag_rebuilt.csv`, `returns_recovery_all_rebuilt.csv`.
