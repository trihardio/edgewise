# Deviations from PREREG.md (each written before the affected result was read)

D1 (in the PREREG already, repeated): hourly design = Kaggle K window, validation = app A window, because no hourly
bars exist before 2020.

D2. **Regime pin.** The PREREG says the DSL label is pinned to `regimes_idx.csv`. The pin of round 14 (`prime_regime`)
writes labels into `regime._MEMO`, but the current `data/regime.py` keeps CLOSES there and labels them in `table()`; its
probe fails (`AssertionError([-1.0, 0.0])`). My pin writes the CSV's closes; checked equal on every session
(`common.pin_idx_regime`). Round 14.5's outputs (book.json 03:35) are older than the last edit of `regime.py` (03:40), so they most probably
ran on an earlier module that kept labels in `_MEMO`; I could not read it (the file is untracked). Its numbers stand
(my 5 bn rerun reproduces them); its scripts do not run on today's file.

D3. **"Unchanged" hourly baseline = fresh engine run, not the round 13 pickles.** The PREREG said "W1's drops, engine".
`trades_replay.pkl` / `trades_design.pkl` were written 2026-12-11 15:22, before the D-186 detector fixes (16:03:
`prior_period`, `anchored_vwap`). A fresh run of the "all" mask reproduces the pickle trade for trade on the four rules
that do not read prior-day or VWAP levels (|dR| 2e-16) and differs on gap-down-reversal, prior-day-high-break,
sweep-reclaim, vwap-reclaim (115 of 130 trades equal in a 14-stock test). All W5 hourly numbers use today's code.

D4. **Hourly gate NaN.** `regime("idx")` reads NaN for an intraday bar whose previous session is more than 5 days old
(`STALE_DAYS`), so a gated rule cannot fire on the first session after a long closure (Lebaran, 4 times in K). My gated
runs include that behaviour (they ARE the DSL gate); the "all" run does not. Reported as a fault, not corrected.

D5. **Controls on the US exit change** are paired: each random draw is run with both exits and the uplift E2 - unchanged
is compared with the uplift on the real signals (the question is whether the longer hold is the signal's edge or the
drift of a basket of survivors). The pool of control (a) is the bars passing the batch filter rules (price, liquidity,
no pump), not "the rule's non-trigger conditions" (gap drift has none).

D6. **Liquidity floors** replace both the W1 constant `FLOOR` and the batch filter's own `min_value_20d` (Rp 1 bn in the
current `config/screener.yaml`; patched in the worker only), so L0 (Rp 0.1 bn) really is "almost no floor".
The 5 bn base run reproduced round 14.5's G2 trade list: 8,305 trades, the same count; 592 of 594 trades equal on a
40-stock test (the 2 that differ in each direction: cause not isolated; the full 838-stock run has the same trade count).

D7. **Round 2 refinement of the gap-drift exit (added 2026-12-13 after reading E2's validation, so the order is not
clean; said here before E3/E4 were run).** E2 (time stop 20 -> 40 bars) beat the unchanged rule on design and on its one
validation read. Two longer stops are added as versions E3 = 60 and E4 = 90 bars (the batch caps swing holds at 126),
gap drift only. Rule fixed now: among E2, E3, E4 take the best DESIGN mean % net at 2x (ties: the shorter); if it is
not E2, its validation is read once and reported next to E2's, and both are flagged as two reads of the 2018+ window.
Counted: 2 more versions.
