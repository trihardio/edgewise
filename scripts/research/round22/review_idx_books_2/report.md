# Review of idx_books_2 (24 December 2026)

I wrote my own voters, planned holdings, five calendars and account (`vb.c`, `vb.py`) from the claim text and ran them on four combinations of price table and nets before opening the lab's code.
The folder of the earlier attempt named in the task did not exist, so all of this is from one attempt. The price tables and indicators are the round 20 reviewer's and lab idx_dead's, not this lab's.

| 2011 to 21 Dec 2026, Rp 100m, after costs | Claim | My rebuild, same table and nets | Doubtful opens of 2013-24 replaced by the day's average |
|---|---|---|---|
| Vote Book, one session sooner | 35.7% / 2.51 / 17.6 | **35.0% / 2.46 / 16.9** | 32.1% / 2.34 / 17.9 |
| Vote Book as it runs today (one start day, 1% band) | 36.3% / 2.34 / 18.3 (five days) | 36.0% / 2.30 / 17.6 | 34.0% / 2.20 / 17.6 |
| Neural Three on five weekdays | 46.6% / 1.69 / 31.2 | 45.9% / 1.68 / 31.5 | **42.6% / 1.58 / 32.6** |
| Neural Three, average single weekday | 46.5% / 1.46 / 39 | 46.4% / 1.45 / 39 | 44.5% / 1.42 / 39 |

A year / Sharpe / worst fall. Daily correlation with the lab's files: 0.978 and 0.999. By year, 2011 to 2026:
- Vote Book sooner (rebuild): 26 46 29 16 2 78 15 4 14 17 88 18 16 40 218 33
- Neural Three on five weekdays (repaired): 22 75 116 15 13 119 1 -17 45 -5 30 70 18 15 329 48

## IDX Vote Book, one session sooner: HOLDS, as a safer version of the same book and not as a richer one
- **The gain is there every time.** On five pairs of table and nets the Sharpe rises by 0.15 to 0.31. Five single net sets: +0.09 to +0.23. At double costs +0.23 (t 2.5).
- **It is small and only half proven.** Careful table: +0.16, t 1.9, better in 10 of 16 years. Filled at the day's average +0.20 (t 2.5), at the next close +0.21 (t 2.3), with only the doubtful opens replaced +0.13 (t 1.5).
  In 2020-24 it is +0.12 at the open and nothing at the day's average.
- **The yearly return does not rise.** With the band chosen each January it is 1 to 3 points a year below today's book in four of the five pairs. The wide band causes that. Sooner and five start days with today's 1% band makes
  37.2% / 2.44 / 16.9 against 36.0% / 2.30 / 17.6 (repaired opens 34.7% / 2.31 against 34.0% / 2.20). **For Rassam, who puts return first: take the timing and the five start days, keep the 1% band.** At double costs the two bands
  are level at the open (28.9% / 1.97 with 1%, 27.2% / 1.99 with the wide one); on repaired opens the wide one is better (27.3% / 1.99 against 27.1% / 1.86).
- **Luck:** random names from the rules' own lists 24.7% / 1.55, best of eight 27.7% / 1.69. IHSG at the same swings 2% a year before dividends; beta 0.30.
- **Look-ahead:** none found. With everything after 2 May 2023 scrambled, no earlier target moved. (The nets' own training was checked in round 19.)
- **Few winners:** without its best 10 of 415 names 25.1%, best 20 17.9%. Only names over Rp 3 bn a day 22.2%. Without 2025 27.6%, without 2021 and 2025 24.1%. (The lab's 26.2% and 20.5% divide by all 16 years and are too low.)
- **Orders:** one session late 33.0%; Rp 1 bn 36.2%; idle money without interest, as the app has it, 32.5%.
- **Bars:** no held name moved over 36% in a day; nine of the biggest winners match the exchange's file in 2025-26, dividends aside.

## Neural Three on five weekdays: WEAKER
- The numbers rebuild, but the fills flatter this book more than the Vote Book, and the claim does not say so. Against real minute bars (November 2021 to January 2023) its buys cost 0.20% more than the table's open (t 1.7) and its sales
  bring 0.26% less (t -2.3), at 15 times turnover a year. The Vote Book: buys -0.02%, sales -0.25% (t -2.0), about 1 point a year. Plan with **42.6%**, not 46.6%.
- **The gain is plain spreading.** Five accounts side by side do as well as the one netted account (+0.01 Sharpe for netting, -0.06 at average prices); four names on one weekday do too (48.4% / 1.66 / 33).
  Against the average weekday +0.22 (t 1.8) at the open, +0.17 (t 1.3) repaired.
- It is still the sensible way to run Neural Three: one weekday gives anything from 38% to 57%, and nobody can know which.
- Single net sets: 40.5% to 45.3%. Double costs 30.5% (27.6% repaired), fall 45 to 47. Without its best 10 names 21.8%. Repaired and without 2025 32.6%. Random names from the strongest fifth: 4%, best of eight 11%.
- **Moonshot stays the right tier.**

## Differences between my code and the lab's, all small
The lab picks the neural voters separately for each start day (I pick on the mean of the five), does not limit planned buys by the voter's cash (I do), and lets a new year's voters start one session later.

## Not proven
- Yahoo's opens copy the exchange's OpenPrice field (equal on all 14,686 liquid stock-days of 2020-21 where both exist), and that field is not always a real first trade. Minute bars exist only for November 2021 to January 2023, so the error
  in the other years up to 2024 is assumed, not measured. The day's average is also a later fill, so the repaired figures lean to the careful side.
- Before 2020 up to 46 dead companies a year are still missing. In 2011-12 the open is the day's close, so those years fill later than claimed, not earlier.
- Both rules sit on families, nets and mixes that rounds 19 and 20 designed on these same years. No rebuild removes that.
- NOT_CHECKED: the change needed in `src/lemma/forwardtest/idx_vote.py` and `idx_neural.py`; the lab's other findings (sharia index, order queue, KSEI files).

Files: `returns_rebuilt_vote_book_sooner.csv` (as claimed), `returns_repaired_vote_book_sooner.csv`, `returns_repaired_neural_three_five_days.csv`. Scripts: `r1.py` rebuild, `r2.py` fills, stress and costs, `r3.py` Neural Three, luck, seeds
and look-ahead, `r4.py` repaired opens, `opens.py`, `minutes.py`, `bars.py`, `nets.py`. Outputs in `data/`.
