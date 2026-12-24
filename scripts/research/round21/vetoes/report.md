# Lab vetoes: a do-not-hold list for the books we already have (2026-12-24)

**Answer.** Two lists help. Coins whose borrowing cost is over 100% a year or that have a supply unlock over 5% within 30 days should not be held long: all five coin books do better.
On IDX a list of negative-equity stocks, fresh LQ45/IDX30 joiners and director sales lifts the nine books, but most of the gain is 2026 and the evidence is thinner.
Team and fund sell posts, paper-seller filings, 8-K material-weakness flags and closed-end fund rights sales do **not** help. 875 versions were tried.

## 1. Coins: borrow over 100% a year, or unlock over 5% of supply in the next 30 days (`coin_books.py`, `coin_final.py`, `coin_roll2.py`)
A flagged coin gets no long weight; its money goes to the book's other longs (at most 2x each). Shorts are untouched. Borrow = OKX loan rate, daily mean, flag lasts 3 days.
Unlock = DefiLlama schedule, counted only after the day the schedule was first published. Rolling column: each January the best of seven ready lists on earlier years.

| Book, 2024 to 21 Dec 2026 | Before: a year / Sharpe / worst fall | Rolling list | Fixed list | Twins beaten (fixed) | 2x costs, before to fixed |
|---|---|---|---|---|---|
| Big Money Lean | 48.4 / 1.85 / 17.1 | **52.2 / 1.94 / 17.0** | 54.2 / 1.99 / 17.0 | 99% | 41.3 to 46.7 |
| Flow Book v2 | 49.4 / 2.68 / 6.9 | **51.4 / 2.74 / 7.0** | 52.8 / 2.80 / 6.7 | 94% | 42.0 to 45.1 |
| Winner Picker (average) | 37.3 / 2.17 / 14.8 | **39.5 / 2.25 / 14.5** | 39.4 / 2.24 / 14.5 | 88% | 31.7 to 33.7 |

- Gain by year of the rolling list (points): Lean +0.4, +1.1, +6.2; Flow +1.9, +0.4, +1.9; Picker +1.1, +0.7, +2.9. Difference t: 2.6, 1.8, 3.0.
- Mean of five books, fixed list, 2023 on: +2.2 a year, Sharpe +0.07, t 3.0; 100 twin lists (same days, another long of the same book) average -0.9, none as good. ML Book +1.0. Rotation: +0.1 fixed, -0.5 rolling.
- Flags one or three days late give nearly the same. Unlock flags moved 90 days give +0.2 to +0.4 in Flow, but +1.8 to +2.8 in Lean: part of Lean's gain is the kind of coin, not the date.
- Without its best five coins the list still adds +1.1 (Flow), +2.4 (Lean), +0.5 (Picker). 55 to 84 coins were hit.
- A yearly choice from **all** single flags (team posts, watch list, leverage cuts included) fails: Flow -4.6, Picker -2.0, Rotation -4.5, Lean +3.0, ML +1.1. The list works because it is short.
- **Team and fund sell posts hurt:** Flow -3.2 a year, Picker -0.6; Lean +0.9 and Rotation +0.6 are noise. The full list the mission asked for (posts included) is t -0.6 over five books.

## 2. IDX: nine books (`idx_flags.py`, `idx_books.py`, `idx_final.py`, `idx_kill.py`, `idx_twin.py`)
Flagged = never bought, and sold at the next open. Flags: letter E (negative equity) while it shows, LQ45/IDX30 joiners 60 sessions, director sales 60 sessions, MSCI deletions from notice to effective day.
Books: Leaders ten and five, Neural ten and three, Vote, Trend State, Rescue, Quarter Opener, Event Book. Each is run through its reviewer's own simulator.
Rolling: each January keep every flag and window with 8+ finished cases and t over 1 so far (2022 on).

| Nine books, equal money | Before | Rolling list | Mission list as written |
|---|---|---|---|
| 2022 to 2026, a year / Sharpe / worst fall | 43.0 / 2.72 / 16.3 | **48.8 / 2.98 / 14.7** | |
| 2021 to 2026 | 50.5 / 2.85 / 16 | | 56.6 / 3.11 / 16 |

- By year before: 25.3, 20.8, 26.0, 175.5, 10.7. After: 28.5, 20.9, 29.9, 173.7, 28.3. **2026 is most of the gain.** Without 2026 the pooled gain is +1.9 a year and only 4 of 9 books are up (median -0.3).
- Rolling beats 98% of 60 twin lists on return, 100% on Sharpe. At 2x costs +5.5. Mean of single books +6.3, median +4.2; Leaders Five alone is +25.5, a lucky path.
- Trade by trade (218 kills, 82 stocks): the killed part earned -0.7%, the rest of the book +8.2%. Gain +8.7 points a kill after costs, t 2.9, every year positive. Without the best five stocks +5.8.
- **But against look-alike stocks** (same day, same one-year strength and turnover) director sales say nothing: +3.6% v +3.3%. Negative equity does: -10.3% v +2.4% (t -2.3, 13 stocks). Joiners: -3.5% v -0.3% (t -1.5).
- Small fresh check: ten joiners of 2019 and January 2020, an older period, did 5.4 points *better* than look-alikes. The paper ledger has 3 flagged trades of 45: no information.
- MSCI deletions: 4 cases in six years. Entering the monitoring board, letters X, L, M: no use. Director *purchases* are not a reason to sell (+7.8 over look-alikes, t 1.6).
- 175 title cells of exchange notices: 16 above t 2, none below -2. Coming bond maturities look best (t 3.4, 94 kills, every year), untested in a rolling proof.

## 3. United States: dead
- **Insider Scorecard** (`us_vet.py`): paper-seller filings -0.7 a year; the flagged trades earn as much as the rest. Late-filing notices mark losers (-0.4% v +1.4% in 5 sessions, t -2.3) and add +1.4 a year, delisting notices +2.4, on a book that is itself unproven. No twin check was run here.
- **Filing Drift**: paper sellers -0.8, 8-K material weakness -1.9. A share-sale list (3.02, form D, S-1, S-3, 424B) gives 19.9 to 21.9 and Sharpe 1.68 to 1.94, but +15.7 of it is 2022, and a yearly choice of vetoes loses 4.1 a year.
- **Discount Snapback** (`snap_vet.py`): leaving funds in a rights sale costs 1.7 to 3.3 a year; other dates for the same funds do as well.

## What could break it
- The loser facts were found in round 20 on the same years. My tests are new for the books, not for the facts. I also dropped team posts from the coin list after seeing them fail; the yearly choice had lists with them in its menu.
- DefiLlama rewrites old supply figures. The first-publication date is respected, the figures may still be corrected ones.
- OKX borrow history on disk covers 80 coins, only the weeks after negative funding. Having such a page at all already adds +2.2 to Flow and +2.1 to Lean, so part of the borrow effect may be that selection.
- IDX director filings start in July 2023, letters in July 2021. IDX results rest on 2021 and 2025, when a few stocks rose many times over.

## Sameness, tier, live source
Changed books are the same bet as their base by design (Flow 0.94 daily, Picker 0.92 daily, Lean 1.00 daily, IDX nine 0.81 daily with the Vote Book).
**Lean + list: WIN. Flow + list and Picker + list: MOONSHOT** (rolling gain positive every year, twins beaten 94% and 88%, short of 95%). **IDX list: MOONSHOT** (thin without 2026).
Live: OKX public loan rates (every coin), DefiLlama schedules (already saved daily for Unlock Jump), IDX daily summary remarks (letter E, index membership), IDX ownership filings.
Suggested wiring: coin list in Lean, Flow and Picker beside an unchanged copy; on IDX start with letter E only, because it is the one flag that also beats look-alike stocks.
Flagged on 22 December 2026: coins BARD (borrow), DBR, FF, GUN, STABLE, SWELL, YB (unlock); letter E added within 60 sessions: CBRE, FLMC, GIAA, LAPD, SINI, SWAT.
Files: `returns_*_with_do_not_hold_list.csv`, `trials.csv`; rebuild order: `idx_flags`, `idx_placebo`, `idx_books`, `idx_trades`, `idx_kill`, `idx_overlay`, `idx_final`, `idx_ex`; `flow_w`, `coin_flags`, `coin_books` (once with 60, once with `100 x`), `coin_final picks`, `coin_final`, `coin_roll2`, `finish`.
