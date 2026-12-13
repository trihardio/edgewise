# Round 14.5, workstream A (IDX): pre-registration

Written 2026-12-13, before any return of any version below was computed. Read before writing it: round 14.5
`BRIEF.md`, round 14 `BRIEF_COMMON.md`, round 13 `BRIEF_COMMON.md`, W1's `report.md`, `PREREG.md`, `out/regime_table.json`
(the per-regime cells of the existing rules, which already include validation data), its code. Counted before writing
(no returns): IHSG label sessions (design: bull 2,917, mixed 377, bear 885; validation: bull 1,077, mixed 277, bear 801),
raw label flips out of bear (design 20, validation 16), sessions under the variant labels below (fast-bear: design
1,164, validation 782; drawdown > 15%: 931 / 396; > 20%: 531 / 296), breadth50 first session 2008-03-18, and the
signal counts of four DSL test rules on one stock (BBRI) to check the syntax.

## Data and engine (reused, not refetched)
- Daily: W1's cache `round14/w1_idx_bear/cache/panel.parquet` (838 listed stocks, Yahoo daily 2000-03-30..2026-12-11,
  split and dividend adjusted; survivorship: delisted stocks missing). W1's bar sanity holds (`cache/sanity.json`):
  open copied from close on 55-98% of liquid bars 2006-2014, so design fills are often the next close.
- Engine: `edgewise.backtest.engine.run` through W1's `regime_table.run_stock` unchanged (W1 reconcile: 2,099 trades,
  |dR| = 0 against its simulator; I use the engine itself, so the reconcile is not needed for the daily book). The
  baseline is re-run with today's code and compared with W1's `out/daily_trades.parquet` trade by trade before use.
- Universe = W1's: the live Rp 5 bn 20-session value floor plus `pumps.filter_rules("idx", 1)`, every stock of the
  panel. Batch swing mode as official batches (time stop capped at 126, soft time stop 105).
- Costs: engine IDX costs (buy 0.15%, sell 0.25%, one tick a fill since D-182); 2x = `Costs.scaled(2)`. Lots of 100.
  ARA/ARB: the engine does not model them; W1's drop rule kept: a trade whose entry bar is locked at the upper limit
  all day is dropped; exits on lower-limit-locked bars are counted and reported (W1 fault 1).
- `regime("idx")` is pinned in every worker to `round14/regimes_idx.csv` (W1 `common.prime_regime`, no network). For
  the variant labels below the same DSL call is pinned, in that run only, to the variant series (+1 allowed, -1
  blocked); wiring a variant would need a new DSL function (src change, the lead's call).
- Hourly: round 13 W1 engine trades (`data/results/research/idx_round13/w1_replay/trades_replay.pkl` = Kaggle
  2020-04..2023-01, never tuned on = validation; `trades_design.pkl` = app cache 2024-12..2026-11, tuned on), universe
  A (live top 60), W1's drops (split-like jump in the trade, entry locked at the upper limit), regime = label of the
  last session dated before the signal's day (W1 `out/hourly_trades.parquet` rule).

## The live book (task 1)
- Daily book: `idx-52w-high-hold-v10`, `idx-52w-high-hold-alt-v4`, `idx-calm-uptrend-v5`,
  `idx-elliott-wave3-swing-v11`, `idx-near-high-squeeze-release-momentum`, `idx-turtle-breakout-sweep`,
  `idx-foreign-accumulation` (foreign data from 2021-11-23 only). Hourly book: the 8 `idx-intraday-*-v3`, separately.
- Account: Rp 100 m, 1% risk a trade times the version's risk multiplier, `config/risk.yaml` limits as
  `batch.demo_account` applies them (5% max open risk, 20% max position, 60% IDX bucket, no leverage, sized on the
  realized balance, whole lots), plus the bot's rule that a stock already held is not bought again
  (`forwardtest/bot.py` `why_not`: "already has a trade or order"). Same-day entries in symbol order, ties between
  rules in the order listed above. A multiplier of 0 drops the trade. My account function is checked equal to
  `batch.demo_account` on the baseline with the stock rule off and every multiplier 1 before use.
- Windows: design = signal session before 2018-01-01 (2002-2017), validation = 2018-01-01..2026-12-11, each one
  continuous account. Per validation bear episode (`round14/episodes.csv`: 2018-05-23..2018-11-28,
  2019-09-17..2020-11-04, 2022-12-07..2023-07-18, 2025-01-03..2025-07-11, 2026-04-07..2026-12-11): a fresh account
  with the trades signalled inside it (W1 task 4 rule). Per regime: the continuous account's P&L split by the label of
  each trade's signal session (Rp / Rp 100 m), with trades and mean R.
- Reported per book: total return %, max drawdown %, return / |max drawdown| (MAR), trades taken and skipped, mean R
  of taken trades, sum of R x multiplier over all trades (a view free of the account limits), at 1x and 2x.
- Per rule per version: trades, mean R at 1x and 2x, win %, design and validation, and the rule's P&L inside the book.

## Versions (26 in total, cap 40)
Daily gate versions are engine runs with the gate added to the long entry rules (`batch.stock_spec` rules), so a
blocked signal can free the stock for a later one, as the live scan would. "All 7" = every daily rule of the book.

Task 2, W1's calls (in-sample: W1 chose them from cells that include validation):
1. `W1-BEAR-OFF` (= gate G1): `regime("idx") >= 0` on all 7.
2. `W1-BEAR-Q`: bear OFF cells off (Calm v5, Elliott v11, Near-High Squeeze, Foreign Accumulation: `regime("idx") >= 0`);
   bear REDUCED cells (v10, Alt v4, Turtle) at 0.25x risk in bear.
3. `W1-ALL-OFF`: every OFF and REDUCED cell off: v10, Alt v4, Calm v5, Elliott v11, Near-High Squeeze `regime("idx") > 0`;
   Turtle `regime("idx") >= 0`; Foreign Accumulation removed.
4. `W1-ALL-Q`: OFF cells off, REDUCED cells at 0.25x: v10, Alt v4 bull 1x / mixed 0.25x / bear 0.25x; Calm v5,
   Elliott v11, Near-High Squeeze bull 1x / mixed 0.25x / bear off; Turtle bull 1x / mixed 1x / bear 0.25x; Foreign
   Accumulation bull 0.25x / mixed 0.25x / bear off.

Task 3a, gate labels (all 7 unless said; parameters fixed here, not tuned):
5. `G2`: `regime("idx") > 0` (bull only).
6. `G3-FAST`: blocked when IHSG close < SMA50 and SMA20 < SMA50 (a faster bear).
7. `G4-DD15`: blocked when IHSG close is more than 15% below its 252-session closing high.
8. `G5-DD20`: the same at 20%.
9. `G6-B50`: `breadth(50) > 0.5` added to the four rules without a breadth or regime filter (v10, Alt v4, Calm v5,
   Elliott v11); the others unchanged.
10. `G7-B40`: `breadth(50) > 0.4` on the same four.
   Breadth starts 2008-03-18, so G6/G7 block those four rules before it: their design comparison is made on signals
   2008-03-18..2017-12-31 for both books (the 2002-2017 design result is also shown).

Task 3b, regime exit (an exit at the next open, added with `or` to each rule's own `exit_when`):
11. `X1`: G1 plus exit when `regime("idx") < 0`.
12. `X2`: G3-FAST plus exit when the fast-bear condition holds.

Task 3c, regime-conditional risk (same trades as the baseline, multiplier by the signal session's label):
13. `R1`: bull 1x / mixed 0.5x / bear 0.25x.  14. `R2`: bull 1x / mixed 0.5x / bear 0 (off).
15. `R3`: bull 1x / mixed 1x / bear 0.25x.

Task 3d, recovery window (parent: W1 THR breadth thrust, 8 events, descriptive):
16-17. `D20`, `D60` cells (descriptive, counted): baseline trades whose signal session is not bear and had a bear label
   within the previous N sessions (N = 20, 60), against the other non-bear trades, per rule, design and validation.
18. `D1`: G1 plus blocked in the 20 sessions after a bear label (`lowest(regime("idx"), 20) >= 0` added to
   `regime("idx") >= 0`): tests whether the whipsaw after a bear costs.

Task 3e, other levers (not in BRIEF.md's failed list):
19. `E1` equity throttle: risk 0.5x while the account's realized balance is 5% or more below its peak (known at entry).
20. `E2` volatility-scaled risk: multiplier min(1, m / v) where v = IHSG 20-session close-to-close volatility at the
    signal session and m = its median over 2001-2017 (design data only). Relative of D-168 (EWMA/GARCH concepts as
    signals, 0 of 15); here it only sizes.
21. `E3`: Foreign Accumulation removed from the book (in-sample: chosen from W1's pooled cells, which include
    validation; it has no design trades).
22. `COMBO`: the best adopted gate/exit version (5-12, 18, 1, 3) with the best adopted risk version (13-15, 19, 20, 2,
    4), if both exist; else the two best adopted versions that can be combined. Not run if fewer than two are adopted.

Task 5, new rule (paper-route candidate):
23-24. `N1-40`, `N1-80` "recovery leaders", a regime-filtered child of the 52-Week High family (parent v10, live,
   forward-testing; relative: the measured "strong stock + breadth < 40%" breakouts, OOS -8.6%, failed). Why: the
   stocks that make a new one-year closing high within weeks of an IHSG bear ending are the next cycle's leaders
   (they held up while the index fell); v10's `ma50 > ma200` and `based` filters exclude most of them then. Spec:
   long rules `regime("idx") >= 0`, `lowest(regime("idx"), N) < 0` (bear label within the last N sessions, N = 40 or
   80), `close > year_high` (`prev(highest(close, 250), 1)`), `close > ma50`; entry at the next open; stop 3 x ATR(14);
   exit `close < ma50`; time stop 60; universe as the book. Controls (5 draws each, W1 `rsl.py` method): (a) random
   bars of the same stock inside the rule's own regime filter (the two regime clauses plus the universe), as many as
   it traded, same period; (b) each signal day on a random other eligible stock that did not signal. Same engine
   exits.

Task 4, hourly (Rassam kept the 8 hourly rules scanning, D-187: no change is proposed without saying so):
25. `H-OFF`: W1's hourly table, REDUCED read as off: every rule off in bull; in mixed only Prior-Day High Break,
    Squeeze Release, Sweep Reclaim, VWAP Reclaim on; in bear only ORB and Squeeze Release on.
26. `H-Q`: the same with the REDUCED cells (mixed: PDHB, Squeeze Release, Sweep, VWAP; bear: ORB, Squeeze Release) at
    0.25x and the OFF cells off.
   Hourly books: one account per window (Kaggle 2020-04..2023-01 = validation; app 2024-12..2026-11 = tuned), entry
   and exit at their hour stamps (epoch seconds, explicit unit), same account rules.

## Adoption rule for a book change (fixed here)
A version is ADOPTED when, against the unchanged book:
1. Validation account: total return higher at 1x AND at 2x, and MAR at 1x not lower.
2. Design account: total return at 2x not lower than the baseline's minus 1.0 percentage point (tolerance because the
   design bear cells are small: v10 and Alt v4 have 9 bear trades each).
3. Validation bear episodes: equal or better in at least 3 of the 5.
Ranking of adopted versions: validation MAR at 1x. At most 3 go to `changes.md` as finalists (plus `COMBO` when it is
itself adopted and ranks in the top 3). Each is marked in-sample when its choice used validation cells (1-4, 11, 13-15,
18, 21, and any COMBO containing them); out-of-sample in choice otherwise (5-10, 12, 19, 20), though every validation
number is still one look at data round 14 has read.
A version that fails is reported with its numbers as "would hurt" or "no effect".

## Paper-route pass rule for N1 (round 14 rule, stricter where marked *)
- Design (signals before 2018): >= 30 trades and *>= 20 independent signal days; mean R > 0 with the day-clustered
  bootstrap 5th percentile > 0 (2,000 draws); PF >= 1.2; mean R > 0 at 2x; beats both controls (mean R above the
  control's mean over draws, at 1x).
- Validation (2018-01-01..2026-12-11): >= 30 trades; mean R > 0; > 0 at 2x; PF >= 1.1; > 0 without the best 5% of
  symbols; beats control (a); positive in at least half of the recovery episodes it traded in (episode = the trades
  signalled after the end of one validation bear episode in `episodes.csv` and before the next one begins).
- At most one finalist of the two (the higher validation mean R at 2x if both pass). A finalist goes to `changes.md`
  as a paper-route candidate (0.25% risk, `paper_route: {since: ...}`), with its book effect at 0.25% risk. Targets
  reported, never forced: win rate > 60% (with break-even), planned R:R >= 2 (none: rule exits), +3% net a trade.

## Not in scope / not retried
BRIEF.md's failed list (sector gate, ranking, sets, meta-labeling, the 36 exit versions, jump/EWMA/GARCH signals, MSCI
drift, lower entries, hourly v3 on 2020-23 bars, fundamentals filters, confirmed trades, Elliott/ABC/Harmonic). No
exit-shape changes besides the regime exit. No new data fetched.

## Deviations
Logged below with the reason, never made silently.

1. (Clarification, 2026-12-13, before any hourly result.) Version 25's name says "REDUCED read as off" but its rule
   list keeps the REDUCED cells on (mixed: PDHB, Squeeze Release, Sweep, VWAP; bear: ORB, Squeeze Release). Run as
   the rule list says (OFF cells off, REDUCED cells at full size). The literal reading (REDUCED off too) turns all 8
   hourly rules off in every regime: that book is cash (0%, no trades) and is reported as such, not as a version.
2. (Addition, 2026-12-13, after the first book results.) The demo account takes 683 of 3,194 validation trades of the
   baseline (2,022 skipped for open-risk room, 489 for a stock already held), so the result depends on which same-day
   signal goes first (symbol order). Added: `noise.py` reruns every version's accounts with 50 random same-day orders
   (each trade's random key is a hash of seed, stock, rule and entry day, so a trade gets the same key in every
   version: paired), and reports the median, the 5th-95th percentile and the share of orders in which the version
   beats the baseline. It does not change the adoption rule or its result; it is reported beside it.
3. (Handling, same time.) COMBO = W1-ALL-OFF + W1-BEAR-Q gives exactly the W1-ALL-OFF book (W1-ALL-OFF has no bear
   trades, so W1-BEAR-Q's bear multiplier never applies). It is reported as identical and not counted as a separate
   finalist; the third finalist by the ranking is G2.
4. (Extension, same time.) Deviation 2's 50-order path-noise check is also run on the hourly books and on the book
   with N1 added at 0.25% risk (the prereg's book effect of the finalist). No version is added.
