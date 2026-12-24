# Lab picks_idx: notes

## Plan (24 December 2026, 16:00)
1. Score what he saw: the 24 daily Briefs (20 Nov to 23 Dec 2026, about 250 swing picks since 27 Nov) and the Screener journal, against a random liquid stock of the same day.
2. Replay the swing scan (8 live rule files, 70% of conditions, chart checks, trade grade) on every session with the repaired IDX table (`idx_dead/data/panel_repaired.pkl`).
3. What each grade, setup and market state has earned. 4. A better ranking, chosen in rolling years. 5. Code for the app and a table of honest chances.

## Found so far (24 December, 17:00)
- **Live picks scored** (`live.py`, `data/live.log`): 251 swing picks in the Briefs of 27 Nov to 23 Dec, only 3 of them with the entry fired. Five sessions after buying at the next open: 28% up, mean -2.4%,
  average liquid stock of the same days -4.5%. Intraday picks (128, bought at the open, sold at the close): 26% up, mean -1.9%, random -2.1%. The Screener journal's 135 IDX lines: 130 resolved from prices.
- **The replay equals the app:** `replay.py check`, 300 random rows against `scan.evaluate`, `hunt.confirmations` and `tradegrade.grade_trade` on bars cut at that day: no difference.
- The average liquid IDX stock loses 1.5% in 5 sessions and 1% in 20 sessions after costs (buy and sell at the open, one tick a side).
- Files: `base.py` arrays, `out.py` results of every stock-day, `replay.py` the scan, `table.py` picks + facts, `grades.py` what each grade earned, `rank.py` the new ranking.
- **What the app's list earned, 2010 to 2026** (`grades.csv`, 20 sessions, after costs): all picks 42% up, mean +1.4%, median -1.6%. Grade A 47% / +4.6%, B 42% / +1.7%, C 41% / +0.3%, D 43% / +0.9%, F 39% / -0.8%.
  Liquid stocks only: A 47% / +3.3%, B 44% / +0.9%, C 45% / -0.2%. Fired and liquid 49% / +4.0%, setting up 44% / +0.3%. The random liquid stock loses 1%.
- 90% of the list has not fired. First three a day: +2.4% (45% up), but more than half are stocks under Rp 1 bn a day; the first three liquid ones +0.8 to +1.0%.
- Bad report (worst fifth) in the last 60 sessions: 38% up, -1.7% against +1.0% without (2020 on). Do-not-hold list: 41%, -0.8% against +0.8%.
- Vote Book holds it: 50% up, +2.6%; does not: 43%, +0.2%. Neural best fifth +1.8%, worst fifth -2.5%.
- **The list itself is the limit:** three best by neural + vote from ALL liquid stocks +3.5% (53% up), from the app's list +1.7%.
- FAULT of mine, repaired 17:55: the tick as % of price was a fact of the first learned score. Before 2020 the quoted price is split-adjusted, so it gives away later splits. Dropped from facts and filters.
- The nets (five sets p, q, r, s, u) and the Vote Book weights now come from `idx_dead/data/mirror/new` (trained and ranked on the repaired table, dead names included).
- App fault: `learn._walk` counts a pick from the signal bar's close and charges no costs.
- **New ranking (18:50, `final.py`)**: six scores per liquid stock (neural, Vote Book weight, four boosted-tree scores refitted each January); rank = how many of the six put it in the day's best 5%, ties by the mean.
  Three a day, 2013 to 2026, after costs, against the app's first three liquid picks:
  20 sessions +4.2% (53% up) v +0.8% (44%), difference 3.3 points, t 4.9, 13 of 14 years positive v 7; 10 sessions +1.6% v -0.2%; 5 sessions +0.2% v -0.8% (5 sessions do not pay the costs).
  2x costs +2.8% v -0.6%. One day late +3.9%. Breadth under 40%: +3.6% v -1.4%. Without the best ten stocks +2.4%.
- **Order chosen by the procedure itself each January** (400 forms without a gate, 2015 to 2026): +3.9% (51% up), +3.0 points over the app, t 3.9. Ranks dealt to other stocks: mean -1.1%, best of 200 +0.2%.
  Random names of the strongest fifth: +0.1%, best of 200 +2.4%.
- Vetoes (do-not-hold, bad report) add nothing once the new rank chooses: +4.1% with, +4.2% without. They matter only inside the app's old list.

## Third agent took over (24 December 18:55 by the Mac's clock; the hours written above run ahead of the file dates)
- State found: `lean.py` had replaced the four learned scores by ones on 24 facts the app can feed (`newrank.FACTS`, `models_2027.npz`, numpy equals LightGBM to 1e-7). `final.py order` and `rolling` were rerun
  (17:14), `luck`, `chance.py` and `book2.py` were not. `chance.csv`, `chance.json` and `book2.log` on disk were still those of the first scores.
- Lean version, 20 sessions: +4.0% (53.5% up) v +0.8% (44.3%), difference 3.1 points, t 4.7, 13 of 14 years positive. Same as before, so the app loses nothing by using it.
- The 9,984 picks are only 2,102 stock-months; the mean of stock-months is +2.05%, t 3.4. That is the honest size of the evidence.
- Queued: `data/job5.sh` (chance, book2, luck), `audit.py` (are the big wins real prices), `short.py` (scores aimed at 5 and 10 sessions), `replay.py engine` (plan R against the app's engine).
- **Results of the lean version (19:20):** `leanroll.py`, 132 rank forms made only from what the app can feed, form chosen each January 2015 to 2026: 20 sessions +4.0% (53% up) v the app's three +0.9% (43.5%), difference
  3.1 points, t 4.1; 2x costs +2.5%; without the best year +2.8%; 10 sessions +1.6%; 5 sessions +0.1% (nothing). Best of 200 dealt-out rankings +0.2%, random strong names mean +0.1%, best +2.4%.
- **Skew (`audit.py`):** 25 of 1,477 stock-quarters carry 2.8 of the 4.0 points. Each result capped at +30%: new +1.8%, app -0.9%. Prices agree with the exchange's closes since 2021 (gaps are dividends).
- **As one account (`accounts.py`, 20 names of 5%, a held name is not bought again):** rolling choice 11.7% a year, Sharpe 0.76, worst fall 39%, 2x costs 2.7%, without 2025 6.4%; the app's three -1.5%, fall 70%.
  Smaller than the picks suggest, because names that stay on the list are counted again in the pick average. Correlation with the closest book 0.53 (nine books with the do-not-hold list), Vote Book 0.46.
- **Aiming the learned scores at 5 or 10 sessions** (`short.py`) changes nothing: +0.3% in 5 sessions at best. Five sessions do not pay the costs.
- **A finer chance than the grade fails** (`calib2.py`): told 55-60%, was 47%. Its error is 0.2357 against 0.2359 for the grade table and 0.2361 for "always the average". Show the grade's own record, nothing finer.
- **Last month went against the new rank:** 27 Nov on, 11 days: new three -9.8% in 5 sessions, the Brief's first three -2.0%, average liquid stock -5.0%.
- Plan R: the replay's R equals the engine's except one halted stock (BPII, 5 rows, 250 R together): `data/r_engine.log`. Use percent, or R without BPII.
- Running: `persist.py` (names new on the list v names that stay; smoothing the rank over days; account versions chosen each January).
- **New names on the list earn as much as names that stay** (`persist.py first`): new three on first sight +3.8% in 20 sessions (51% up, n 1,298), later +4.0%. For the rolling choice +2.6% (50% up, n 1,042) and +4.1%.
  Smoothing the rank over 5, 10 or 20 sessions makes it worse.
- **Account version chosen by the account's own earlier years** (`persist.py grid|roll`, `proof.py`): 128 versions (8 rank forms x 4 smoothings x hold 20 or 40 x breadth gate 40%), best 15 by Sharpe kept each January,
  2016 to 2026: 15.7% a year, Sharpe 1.35, worst fall 18.6%, every year up, 2x costs 11.2%, a day late 13.5%, without 2025 10.5%, Rp 1 bn 10.5%. 1 to 128 versions kept: 12.4 to 18.9% a year.
  Random strong names under the same gate: 2.6% a year, best of 20 8.9%. IHSG 1.1% (price only).
  But the Vote Book on the same table and days: 44.5% a year, Sharpe 2.64. Half and half at equal risk 2.26, so the account adds nothing to it. Correlation 0.55; 0.68 with the nine books with the do-not-hold list.
- Running: `agree_live.py` (is `newrank.live` on the app's bars the same as the table?), `grades.py` again without BPII's plan R, `book2.py exits`.

## Finished (24 December, about 20:00)
- `report.md`, `trials.csv` (5,797 versions), `returns_new_three_account.csv`, `newrank.py` + `chance.json` + `models_2027.npz`, `grades.csv`, `chance.csv`, `calibration.csv`, `calib2.csv`. Nothing is running.
- Live feed: `agree_facts.py` gives the same 24 facts and scores (0.995 or more) from the app's bars; `agree_live.py` differs only by refit. Voters are live from 22 December 2026, so check the whole live rank again when the table reaches that day.
- `chance.py` now uses the shipped definition of grade F (no report or do-not-hold flag in it).
