# Review of lab nq_day: nasdaq_day_book (24 December 2026)

**Verdict: HOLDS.** I rebuilt the book from the written rule and the raw LSE minutes before opening the lab's code. Nothing from earlier attempts was on disk.

| 2020 to 22 Dec 2026, after costs, 1x | a year | Sharpe | worst fall | 2023-26 | to 11 Dec 2026 |
|---|---|---|---|---|---|
| Lab, whole contracts from $100,000 | 25.3% | 2.19 | -10.5% | 18.3%, 1.93 | 2026 +11.0% |
| My rebuild, whole contracts from $100,000 | 25.4% | 2.18 | -10.0% | 18.0%, 1.89 | 2026 +10.9% |
| Mine, fractions of contracts (252-day year) | 26.2% | 2.22 | -10.2% | 18.7%, 1.90 | |
| Same, signal orders one minute late | 24.1% | 2.09 | -10.8% | 17.5%, 1.81 | |
| Same, one minute late and 2x costs | 20.2% | 1.79 | -12.2% | 14.5%, 1.53 | |

By year, my whole contracts to 22 December: 2020 +59.2, 2021 +19.5, 2022 +32.1, 2023 +10.4, 2024 +27.2, 2025 +18.1, 2026 +16.4. Daily correlation with the lab 0.996.

## Gaps between the two versions
- Contract change: the lab puts June and September 2022 on Monday; the series changed on Tuesday (18:00 gap). It also removes the bill-rate carry, 15 to 25 bp a quarter less than the real jump. Flatters the nights by about 0.2% a year. Mine removes the jump measured against the cash index.
- 2x costs: 21.6% in the claim, 22.2% in mine once both keep the weights learned at normal costs.

## Attacks
- **Future data:** none found. Noise, yesterday's move and weights use earlier days only.
- **Fills:** night and opening-range orders use the price of the same second as their signal. One minute late costs 2% a year, mostly nights (NQ 4.0 to 3.5 bp a day, ES 2.4 to 2.0). The band hardly cares: 15 minutes late still Sharpe 2.08 when only band and fade are late. Judge the paper account at 16:01 and 09:36.
- **March 2020 halts:** without day trades on the four halt days the result is slightly better (Sharpe 2.26).
- **Few days:** without the 10 best days 19.4%, Sharpe 1.89; without 20, 15.6%, 1.61; without 50, 7.1%, 0.84. Without 2020: 20.7%, 1.96.
- **Settings:** noise window 7 to 40 days 2.13 to 2.23; no body filter 2.21; other night windows 1.79 to 2.36; day filter at -0.5/-1 1.95 (fall -17%), at -1.5/-2 2.10; no filter and no fade 1.49.
- **Luck, 2023-26:** day filter against 2,000 random skips: 0 as good on both markets. Night size against shuffled sizes: NQ 0.7%, ES 4.1% as good. Always long at night: 0.81 and 0.54.
- **Market exposure:** beta 0.18 to a half NQ, half ES holding. What is left after it: Sharpe 2.14 (2023-26: 1.64). Night half alone: 1.00.
- **Russell and Dow** (lab's grids and code): the band earns nothing there, as the lab says (-0.61, -0.25; with the filter -0.17, 0.03).
- **Freeze:** hashes match, and every design script stops at 2022. The later files were on disk all the time, so the blind test rests on the scripts. Rounds 19 and 20 already knew that overnight rebounds after weakness worked in 2023-26, so the night half was not fully blind.

## What to expect
- The proof for the future is 2023-26: about 18% a year, 14 to 17% with late orders and dearer costs.
- 2026 leaned on nights: NQ nights +9.8%, day pieces together about +2%. One weekend (20 to 23 November 2026) gave +4.4%.
- Needs about $50,000 or more: from $25,000 whole contracts round to nothing (0.4% a year since 2023). From $100,000 in January 2026: +16.0% against +18.4% in fractions.

## Not checked
A live five-minute feed; the true spread of MNQ and MES at 16:00 and 09:30; all pieces 5 to 15 minutes late together; the 2x leverage line.

Code: `prep.py`, `grid.py`, `rebuild.py`, `attack1.py` to `attack3.py`, `minute.py`, `roll_check.py`, `cmp.py`, `other.py`. Returns: `returns_nasdaq_day_book.csv` (rebuild), `returns_nasdaq_day_book_1min_late.csv` (fractions, one minute late).
