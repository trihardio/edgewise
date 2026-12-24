# Round 22: handover to the closeout tab (2026-12-25, 00:36)

All 20 labs and all reviews are in: 33 claims, 24 HOLD, 9 WEAKER, none BROKEN, 54,390 versions. Nothing is wired and nothing outside `scripts/research/round22/` was written.

- `survivors.json`: every claim with verdict, reviewer's numbers and returns file. `results/all_final.json`: the full answers of labs and reviewers, with the exact rules.
- `results/dropped.md` (239 dead ideas, for the vault), `results/faults.md` (128), `results/next.md` (127). `STATE.md`: the log. `<lab>/report.md` and `review_<lab>/report.md`; the review of us_books_2 wrote
  no report.md, its reasons are in `all_final.json`.
- **Still running:** the portfolio and its review (`portfolio/`), and a check of how much missing dead companies flatter Filing Drift and Insider Scorecard (`review_us_dead/`). A second message follows.

The order below is the lead's choice, not Rassam's. How to wire: `../round19/WIRING.md` and `../round21/WIRING.md`. Use the reviewer's numbers. A changed rule runs in its own account beside the old book.

## 1. Repair (bugs in what already runs)
| Where | What | Source |
|---|---|---|
| `venue_fade.py` | sells about 6 minutes after 00:00 UTC: scan at 23:50, sell at 00:00:05 | `paper_gap/report.md` 3 |
| `us_discount.py` | decides when a tenth of the fund values have moved; about half were still old. Decide again until 15 minutes before the close. Charge the real spread (0.45%) | `paper_gap` 4, 5 |
| `crypto_universe.not_a_coin` | 131 tokenised US stocks count as coins (Coin Rotation) | `paper_gap` 7 |
| `options.py` 293-304 | the Friday condor has a 55-minute window and missed 18 December | `paper_gap` 9 |
| `screener/learn.py` `_walk` | journal buys at the close of the signal bar without costs: shows +0.33 R where +0.08 R was made | `picks_idx`, `picks_coins` |
| `config/universe/ndx100.csv`, `scripts/research/ndx_history` | miss the Nasdaq-100 change of 21 December 2026. In: ANT, GM, HLT, KMB, MDLN. Out: ALNY, CRWV, DXCM, MCHP, ODFL | `ndx_rotation`; check against Nasdaq's release |
| `data/lse.py` | the limit of 60 calls a minute is counted per process, so two jobs together are refused | `ndx_stocks_in_play` |
| hedged Filing Drift | assumes 0.3% a year to borrow IWM; measured 1.1 to 1.8% | `us_books_2` |
| `batch.py` MODES, `exits.py` 129-131 | hourly IDX files are graded and traded with exits they do not state | `rule_files` |
| Vault notes | "the IDX price table lacks companies that died June 2021 to June 2026" is wrong as written: it holds them from 2020 on, the hole is before 2020. Start Here, Dev Board, D-241 note, round 21 note | `idx_dead/report.md` |
| US open prices | Yahoo's open is the first trade, not the auction: 4 to 9 bps too good. Say so on the cards of books that buy at the open | `ndx_stocks_in_play`, its review |

## 2. Put on paper first (reviewed, data feed known, clear use)
| Account | Reviewer: % a year / Sharpe / worst fall | Plan on | Note |
|---|---|---|---|
| **Nasdaq Day Book** | 25.4 / 2.18 / 10.0 | 14 to 18 | 100,000 dollars in whole micro contracts; judge each evening on LSE minutes, as `lit_nq.py` does; fills at 16:01 and 09:36 |
| **Coin Pick Book** | 35.4 / 1.50 / 22.4 (lab's lower figure) | 20 | trade the difference in units, never close and reopen. Also the new order for the coin picks (`picks_coins/coin_rank.py`, `rules.json`) |
| **Vote Book, one session sooner** | 35.0 / 2.46 / 16.9 | as the Vote Book, smaller falls | beside `idx_vote.py` |
| **Venue Fade, average of 128** | 16.9 / 1.54 / 9.4 | 10 | beside the old one, sold at 00:00:05 |
| **Crash Net, average of 384** (or the 12-version form) | 28.8 / 2.65 / 4.9 | 6 | never levered: 53% down inside 10 October 2025 |
| **Lean All Exchanges** | 41.8 / 2.27 / 11.4 | 10 to 25 | 9.5% a year without its ten best coins |
| **Gate Crowd Book** | 34.7 / 1.80 / 11.8 | 10 to 18 | build from Gate's hourly rows: the daily row fills liquidations 1 to 2 days late |
| **Weekend Snapback, new exits** and **late entry** | 52 / 2.52 / 7.1 and 30.5 / 3.45 / 2.8, nine months only | small | only EXITS changes; `tests/test_weekend_snapback.py` line 93 names the old hours |
| **Filing Drift, fresh news only, hedged** | 25.7 / 2.45 / 8 with the dead companies in (`review_us_dead/`; 29.9 without) | 20 to 24 | the live code must turn SEC times from UTC into New York time |

## 3. In the app, without an account of its own
- **IDX picks:** the new order (`picks_idx/newrank.py`) and the honest chance beside each grade: A 53% up after 20 sessions, B 51, C 44, D 39, F 35. Count shares in adjusted units.
- **"Will not close below":** `sure_calls/sure.py`, floors that were right 98 to 99% of the time over 1 to 20 sessions. It answers None where the promise failed. Show the size of the loss when wrong beside it. It needs a table
  built from the lab's data folder.
- **Rule files:** install `rule_files/yaml/idx-year-high-leaders.yaml` (27.9 / 1.65 / 26.0; the same bet as 52-week Leaders). Mark the ICT files and the others named in `rule_files/report.md` as "do not trade". Delete nothing.
- **Commodity picks:** `picks_commodities/picks.py`, right about 55 times in 100 after 60 days, worth about 3% a year over cash in real funds.
- **Do-not-hold list for small US companies:** `nasdaq_small/do_not_hold_2026-12-21.csv`.
- **Green days:** share of green days, weeks and months for each account (`green_days/report.md`), with the plan figures, not the tested ones.

## 4. Later, or only as a long shot
- Strongest Few (39.4 / 1.04 / 43.5; plan on QQQ with bigger swings; no ranking before 126 sessions of the same company), IDX Opening Range Break v4 (42.3 / 2.12 / 15.3; needs a change in the app),
  Report Day and Report Week (12.4 and 11.0), Overlooked Results hedged (10.8), China Commodity Ranks (5.1), TruEV Early Bird (a few hundred dollars at most).
- Opening and Overnight Auction Pairs, Echo Book: they need pre-market prices and real auction fills every morning, and the pairs make 6% at double costs.

## 5. Not to paper
Crowd Fade and "both lean accounts in one" (the same bet as Lean All Exchanges), After a Scare (1.9 points above bills, ten scares), Notice Night, Thrown Out, Insider Scorecard in the evening, Neural Three on five weekdays
(a calmer weekday average of a book that runs; the closeout tab may add it if time is left).

## Before a release
- Files git would take: about 1,718, 17.7 MB. None names the account or the home folder at 00:36: check again.
- `make app-check` after adding accounts; tests cannot reach the internet; next free decision number D-247, read the top again. Commit, push and release wait for Rassam's own word.
