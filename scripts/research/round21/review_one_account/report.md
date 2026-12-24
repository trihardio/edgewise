# Review of one_account: Shared Coin Account (2026-12-24)

**Verdict: HOLDS, as a small saving.** Netting saves about 1.0 point a year at the claimed costs, 0.7 at the books' own costs, and 0.4 if small coins really
cost 0.03% of slippage. Two trade lists were wrong, and the two errors nearly cancel. The 23% a year is the past return of books picked on these same years;
this lab did not find it.

| 2022 to 30 November 2026, 1x, after costs | a year | Sharpe | worst fall (daily closes) | 2022 to 2026 |
|---|---|---|---|---|
| Lab, one account | 23.4% | 3.05 | 3.8% | 12.9, 16.8, 22.0, 37.8, 26.8 |
| My rebuild of the lab's recipe | 23.4% | 3.05 | 3.8% | the same (mean daily gap 4e-8) |
| Corrected, separate accounts | 21.6% | 2.94 | 3.6% | 10.2, 14.0, 19.6, 35.3, 28.6 |
| **Corrected, one account** (`returns_shared_coin_account_corrected.csv`) | **22.8%** | **3.09** | **3.5%** | 11.3, 14.9, 20.7, 37.1, 29.6 |
| Corrected, all costs doubled | 16.0% | 2.24 | 4.4% | 7.3, 10.2, 13.8, 26.1, 21.9 |
| Corrected, without 2025 | 19.3% | | | |

## How it was rebuilt
I built 4-hour prices and funding from the raw hourly bars (682 Binance and 190 Bybit contracts, dead ones in) and my own netting engine. The engine ran before I
opened the lab's `engine.py`; I had read the lab's report and notes. The lists of trades are the lab's. I did not write the eleven books again, but tested the lists.

| Saving, points a year | 1% on memecoins | 0.15% a side on every small coin |
|---|---|---|
| Lab | 1.0 | 0.67 |
| My engine, the lab's lists as they are | 1.02 | 0.67 |
| The same, only trades stamped at the same moment may cancel | 1.01 | 0.67 |
| The same, only the five daily books may cancel | 0.60 | 0.44 |
| ML Book at its right size (fault 1) | 1.10 | 0.74 |
| **Also, New-venue Fade may not cancel (fault 2)** | **0.97** (0.98, 0.78, 0.95, 1.32, 0.75) | **0.66** |
| ML Book and Winner Picker with the round 19 reviewer's own weights | 1.21 | 0.81 |

- With 0.03% slippage on every small coin the corrected saving is 0.38.
- It is there on all 1,795 days, and the best ten hold 2% of it. Leaving out any one book gives 0.68 to 0.98 (the lab's lists). Miner All matters most.
- The lab resets the books to equal money for free. With every resize charged (reset each day, month or year) the saving is 1.05 to 1.23.

## Faults
1. **The ML Book list is too small.** Its trades have a gross of about 0.67, while the return file is at gross 1. The replay matches the file at 0.9997 only after
   multiplying by 1.48. The lab therefore counted too little ML cost and too little saving (`r7_scale.py`).
2. **The New-venue Fade list is the wrong version.** Its returns are the corrected ones (2025: 7 days, Upbit only, delisted coins in). Its trades are from the
   uncorrected chain (2025: 30 days). They should not count until the list is rebuilt (`r6_venue.py`).
3. **Flow Book v2 is the 43% version.** That file is the average of all versions, with layers chosen afterwards. The year-by-year version makes 34%. With it the
   account makes 22.5%, so the claimed 23.4% is not a pure rolling number.
4. **Hedge costs.** Listing Short 2 and Unlock Jump Short paid 0.105% and 0.15% on hedge coins in their own tests, while the saving credits up to 1.05% on
   memecoins. One price list for everything moves the level by 0.1 point.

The corrected series uses the reviewers' rolling rebuilds of Flow Book v2, Flow Machine, ML Book, Winner Picker and Big Money Lean, one price list, and faults 1 and 2 repaired.

## Limits
- **The event lists do not replay exactly.** The other four daily lists match their files at 0.999. Bounce, listing, unlock, venue, team and lean reach
  0.4 to 0.8. Stops inside a 4-hour bar look like a large part of it. This can touch only the 0.4 points of saving that need event books.
- **Worst fall inside the day is not known.** Both figures above use daily closes. My 4-hour replay shows 6.3%, but it carries the replay error just named.
- **Small accounts:** at $10,000 about 44% of the traded money sits in orders under $5, about the smallest order Binance takes. At $100,000 it is 4%.
- Memecoins at 1% use today's list (71 coins). About a third of the saving comes from that harsh price.
- Same bet as Flow Machine (0.71 daily) and Flow Book v2 (0.70).
- NOT_CHECKED: December 2026 for the account, and whether the live books can all send their orders at the same moment.

## Files
`build.py` prices, `r1_books.py` book replay, `r2_net.py` own engine, `r3_level.py` corrected level, `r4_strict.py` timing and slippage, `r5_diag.py`, `r6_venue.py` and
`r7_scale.py` faults, `r3_cfg.py` paths. Outputs are in `r1.txt` to `r7.txt` and `same.txt`.
