# Lab idx_dead: notes

## Table ready (24 December)
- `data/panel_repaired.pkl`: same keys, days and columns as `round19/idx52w/data/panel.pkl`. From 2 January 2020 it is identical. Before that it has 115 more names.
  Load it instead of the old one. `coverage_by_year.csv` holds the check by year.
- The reviewers' own tables (52-week, neural, rescue, vote), rebuilt on the repaired prices: `data/mirror/new/scripts/research/round19|round20/review_*/data/`. `data/mirror/old/` holds the same
  code on the old prices. Never write to rounds 14 to 21: these are copies.

## For the other IDX labs
- **The known fault is not true as written.** The old table holds every company the exchange listed from 2 January 2020 on, dead ones included: 988 four-letter codes, 43 of them left the
  exchange, 96 stop trading between June 2021 and June 2026. The 33 companies the press counts as delisted from 2024 to 10 November 2026 are all there. Round 21's check
  (`round21/idx_reports/check.py`, part 2) looked for series that end in `round20/idx_improve/data/np/C.npy`. That array is the close carried forward, so no series in it can end.
  The same check on `tr.npy` (traded that day) finds 45. **From 2020 on the old table is safe to use for dead names.**
- **The real hole is before 2020:** 130 of 672 companies listed in January 2020 had no older price. On a day in 2019 the old table had 162 tradable stocks, the repaired one 197.
- **A stock that stops trading while you hold it:** the simulators differ. Leaders and Rescue keep the last price until the exchange strikes the name off (often years), Neural keeps it for ever,
  Vote writes off half after 60 sessions. Say which you use.

## State
- `names.py` exchange codes with first, last and last traded day; `need.py` the 130; `fetch.py` Kaggle files; `check.py` their quality; `repair.py` raw cache; `mirror.sh` copies;
  `panels.sh old|new` tables; `patch.py` one write-down switch (WD) in every simulator; `table.py` the repaired table.
- Done: books rerun on both tables, nets refitted on both, write-downs of 50, 90 and 100%, bound for the companies still missing, foresight test, `report.md`. Nothing is running.
- Results: the repair lowers the average version by 0.4 to 1.4 points a year in 2011-26 and by nothing after 2020. A random buyer was flattered by 2.2 points a year in 2011-19. Knowing the deaths in advance would not have helped the books.
- Still open: 17 companies in 2019 and up to 46 in 2011 have no free price source (list for 2009-20: `data/delisted_2009_2020.csv`). Dividends of the 115 names are not in.
- Not used: seputarforex.org closes its pages to Claude in robots.txt (read once before I had seen that file; nothing from it is in here); bisnis.com refused the request.
- `data/mirror/` shows as 10 GB but shares its blocks with rounds 14 to 21 (copy-on-write). It can go once nobody needs the reviewers' code on the repaired table.
