# Round 14: rules every workstream follows (written by the lead, 2026-12-11)

Repo: `.`. Python: `.venv/bin/python`. Owner: Rassam. Paper trading only.

## What Rassam asked (2026-12-11, his words)
"im very disappointed in the previous round of improving the strategies, absolutely nothing changed, you have to do
better. you need to rethink about how you are going to approach this, different approaches, different ways that fail
before and change them and restrategize everything. at this point if theres no change then why am i even doing another
round?"

Rounds 10-13 all ended "nothing passes". The lead's diagnosis, measured 2026-12-11:
1. **Both markets are in bear regimes.** IHSG 5,194 (−39% over 252 sessions, under its SMA200 of 6,352, breadth50
   0.21-0.25); BTC 46,819 (−44% in 63 days, under its SMA200 of 70,036). The two forward-testing strategies (IDX 52-Week
   v10, Alt v4) are long-only breakouts; the IDX scan has fired nothing since `breadth(50) > 0.5` last held on
   2026-09-24 (IDX paper: 0 closed trades, 1 open, INTP).
2. **Crypto paper book, 271 closed trades** (`data/portfolio/paper.json`, read-only): longs 148 trades −0.098R mean;
   shorts 123 trades +0.129R. Intraday level-limit shorts 89 trades +0.333R, 56% won; intraday level-limit longs 113
   trades −0.072R; ICT Sweep CISD POI 44 trades, −0.476R short / −0.121R long. Most were opened late Nov - Dec 2026.
3. **History is spent.** Every round designed on the same 2018-2026 bars, then failed its one held-back look.
4. **Every earlier test averaged over all regimes**, so a rule that works only in bear markets was judged by its bull
   years too, and the live market is the bear case.

## What changes this round (approved by Rassam, 2026-12-11)
- **A. Regime first.** Every rule is scored inside regimes, using ONE shared definition: `regimes.py` in this folder
  (`regimes_idx.csv`, `regimes_crypto.csv`, `episodes.csv`). bull = close > SMA200 and SMA50 > SMA200; bear = close <
  SMA200 and SMA50 < SMA200; mixed = otherwise. Index for IDX = IDX:COMPOSITE; for crypto = BTCUSDT daily. The label of
  session t uses closes to t: it may gate a decision at t's close, filled at t+1 or later. Do not redefine it; if you
  need a variant (breadth cut, shorter averages), declare it in your prereg as a variant and report the shared one too.
- **B. Profit sources other than entry timing** (options premium, closing auction).
- **C. The future is the held-back test.** A NEW rule that passes design AND validation on history (rules below) goes
  to paper as an "unpassed" forward test at **0.25% risk a trade**, stopped at **−5R total or after 30 trades averaging
  below 0R**, promoted only at **30+ trades averaging +0.15R or better**. A rule that already FAILED a held-back look in
  an earlier round stays out (read `vault/30-Research/Crypto research ledger.md` Table C and the IDX round notes; a
  regime-filtered version of a failed family counts as new only if you say so, name its parent and its parent's
  result). So: no historical holdout look is required or spent this round; design and validation must still be honest.

## Episode splits (fixed by the lead; from `episodes.csv`)
- **IDX bear episodes.** Design: 2008-04-28..2009-04-28, 2013-08-21..2014-02-14, 2015-06-22..2016-02-04 (plus
  2000-2003 if your data reaches it). Validation: 2018-05-23..2018-11-28, 2019-09-17..2020-11-04, 2022-12-07..2023-07-18,
  2025-01-03..2025-07-11, 2026-04-07..2026-12-11 (the live one).
- **Crypto bear episodes.** Design: 2018-03-31..2019-04-01, 2019-11-08..2020-01-27, 2021-06-19..2021-08-18. Validation:
  2022-01-14..2023-01-12, 2024-08-10..2024-10-13, 2025-11-16..2026-08-18, 2026-12-04..2026-12-11.
- Bull and mixed bars are scored too (the bots need to know what to switch off), same design/validation by date:
  design = before 2018-01-01 (IDX) / before 2022-01-01 (crypto); validation = after.

## Pass rule for the paper route (yours may be stricter, never looser; write it in your prereg)
- **Design:** ≥ 30 trades (or ≥ 20 independent event days); mean R > 0 with the day-clustered bootstrap 5th percentile
  > 0; profit factor ≥ 1.2; positive at 2x costs; beats both controls (method item 6 of round 13).
- **Validation (episodes not used in design):** ≥ 30 trades (or ≥ 20 event days); mean R > 0; positive at 2x costs;
  profit factor ≥ 1.1; positive without its best 5% of symbols (crypto: without its best 3 coins and best 10 days);
  beats the in-regime random control; positive in at least half of the validation episodes it traded in.
- Versions: at most 40 per workstream across all families, counted and listed. Finalists: at most 3 per workstream.
  Report the number of versions tried beside every finalist (a big search inflates the best result).
- Targets to report truthfully and never force: win rate > 60% (with break-even win rate beside it), planned
  reward:risk ≥ 2, IDX mean net ≥ 3% a trade.

## Everything else: as round 13
Read `scripts/research/idx_round13/BRIEF_COMMON.md` and follow, unchanged: "Tooling quirks", "Method (fixed)" items 1-8
and 10 (prereg before results, bar sanity, no lookahead, costs incl. IDX ticks/lots/ARA-ARB and crypto funding,
prefer the official engine, both controls, universe = what the live scan trades, the per-cell report), "Hard limits"
(write only in your own folder; never edit src/, strategies/, config/, vault/, tests/, ui/, data/portfolio/ or live
logs; no state-changing git; no make agent, no bot Play, no servers, no live scan CLI; free public data only, no logins,
no keys; do not spawn agents), and its notes on the Kaggle IDX intraday set. Round 13's pass rule (its item 9) is
replaced by the one above.

## Hand-back (every workstream)
`report.md` in your folder: the prereg (and any deviation), a table per family and cell, the regime table for the
existing rules you scored, finalists with the exact rule (DSL YAML where the DSL can express it, else the Python
function and file), the paper-route verdict per finalist against the rule above, what you could not test and why, and
the bugs or data faults you found. Keep the final message under 400 words: verdict first, then finalists, then faults.
