# S2 IDX ledger scout: hand-back (saved by the lead, 2026-12-22)

Note written: `vault/30-Research/IDX research ledger.md` (103 KB). Frontmatter: the 5 keys asked. All 52 wikilinks
resolve. Nothing else edited.

Rows: round map 15. Table A 82 (I01-I82). Table B 34. Table C 24. Table D 18. List E 26. List F 15. What runs today 17.
Contradictions 15.

## Top 8 open ideas (List E)
1. Closing-auction markdown, larger threshold, if a post-closing buy is proven fillable (the only gross edge found;
   validation 2022-07..2023-01 unread).
2. 15-minute designs (minute data only 2021-11..2023-01).
3. Survivor-free IDX universe / delisted stocks.
4. A held-out hourly IDX window (none on disk).
5. Sector gate rebuilt properly (`sector_rank`, pre-2021 labels are backfilled).
6. Meta-model as a position sizer; earnings drift with a real surprise.
7. FTSE and LQ45 rebalances.
8. Near-miss route skips the regime gate (one-clause fix in round 15 W5 A1, not wired, D-196 kept it).

## Top 8 failure causes (List F)
1. Regime, not entry (breadth; 2026 bear loses on all six).
2. Costs vs small moves (a tick = 0.08-0.09R; closing markdown nets +0.53% vs 3% target).
3. A few runners pay for all, so every win-rate lift cuts return.
4. Resting limits fill losers, miss runners (VWAP -0.29R filled vs +0.82R unfilled).
5. Design-year gains vanish on unseen years (sector gate +542% to +4.8%).
6. Best-of-big-search is luck (candidate A DSR 0.000-0.024).
7. A few years/stocks carry it (2021+2025 = 343 of 424R; JARR 94R of 266R).
8. Random-entry control or data faults (Recovery Leaders random +0.62R; Yahoo open = close pre-2015).

## What runs today
v10 and Alt v4 are forward-testing (grade A). Calm v5, Elliott v11, Foreign Accumulation, Squeeze, Turtle and the 8
hourly v3 rules are backtesting (grades C or D). Recovery Leaders is on the paper route, ungraded. All 7 dailies carry
`regime("idx") > 0`.

## Paper (scout's count of `paper.json`, read only)
22 closed, -18.33R. VWAP v3 0/8 -8.45R; ORB v3 1/8 -6.77R; v10 0/3 -0.69R; Alt v4 0/1 -0.24R; Gap-Down v3 0/1 -1.07R;
Alt v3 0/1 -1.12R. 21 of 22 closed and all 23 open positions are near-miss-route trades (D-193), not fired setups.
Lead's check: confirmed. The one other closed trade is IDX:INTP, Alt v3, opened 2026-11-30 (`how: possible`,
`fired: False`), before the near-miss switch.

## Also flagged
D-129's "v9" and "Alt v4" are different rules from the later files with the same names. The demo figures +263.8%
(ticker order) and +190.3% (median of 50 orders) are the same book.

## Skipped by the scout
The per-version backtest notes below the strategy-note tables and the round 13 W2/W3/W5 report files were not opened,
so some numbers come through the vault notes, not the raw reports. No figure was re-measured.
