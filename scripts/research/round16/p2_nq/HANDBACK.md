# Phase 2, NQ/ES five passes: hand-back (saved by the lead, 2026-12-22)

S1 (I1g3) has no counted pass, so v5 = v0. S2 (O1g4, a candidate, not a finalist) has one counted pass. Its v5 beats v0
on validation, but it still fails the paper route. Neither strategy reaches grade B.

Before any pass W1 was reproduced exactly. I1g3: NQ 2,042 and ES 2,069 trades, identical to `ref_I1g3_*.csv`, design
2,472 trades at +0.1066R. O1g4: 1,698 design trades at +0.1044R, the same entries and R as W1's file.

## Passes that counted (bar: 5% a pass, Rassam 2026-12-22)
- **S1: 0 of 5.** Its choose half earns about 0R (-0.003R); its check half earns +0.226R. Every pick that lifted
  choose lowered the check return, so none counted: half-size shorts, a 3R target, an entry buffer, a 2R target, the
  gap weight.
- **S2: 1 of 5.** Pass 1 counted: skip the day when the first 5-minute bar's body is under 25% of its range. Passes
  2-5 failed on check: vol-target size, half size in mixed regime, half-size ES (flagged "seen on validation by W1"),
  and a stricter 0.35 body.
- Candidates run: S1 24, S2 18 (limit 30). Each was written in `PASSES.md` before it ran.

## v0 against v5 (demo at 0.25% risk, 1x costs; % a year / max drawdown / trades a year)

| | Choose | Check | Validation 2023-26 (read once) |
|---|---|---|---|
| S1 v0 = v5 | -0.79% / 12.3% / 429 | +23.76% / 6.2% / 395 | +7.38% / 12.1% / 416; +0.075R, PF 1.17 |
| S2 v0 | +3.38% / 9.4% / 281 | +10.63% / 14.0% / 285 | -1.42% / 15.1% (hit the 15% halt) / 378; +0.007R, PF 1.01 |
| S2 v5 = v1 | +8.03% / 8.8% / 231 | +14.72% / 7.6% / 234 | +3.41% / 14.6% / 308; +0.053R, PF 1.07 |

S2's gain fades from tuning to validation: +0.143R on choose, +0.245R on check, +0.053R on validation.

## Paper route and grade B (validation)
- **S1:** 12 of 13. Fails only "without its best 10 days" (-0.032R). Win rate 39.7% against a 36.0% break-even. On
  grade B it misses PF 1.3, +0.15R, the 25% drawdown at 1% risk (42%) and Monte Carlo dd95 35% (67%).
- **S2 v5:** 11 of 13. Fails PF >= 1.1 (1.069), and goes negative without its best instrument (-0.052R) and without
  its best 10 days (-0.080R). ES loses (-0.052R) while NQ earns (+0.129R). Win rate 25.4% against 24.2%. Not grade B:
  1% drawdown 50%, Monte Carlo dd95 82%, OOS/IS 0.27.
- At 1% risk every version hits the 15% drawdown halt within 16-69 trades.

## Faults found
1. The first score rounded the return to 2 decimals, which mattered for one borderline candidate. Fixed after pass 3
   and passes 1-3 re-decided (`recheck_p13.py`); no pick and no verdict changed.
2. The S1 controls use a different random-draw order from W1's, so the control numbers differ slightly. The "beats
   both controls" verdicts are unchanged.
3. Importing W1's `val.py` wrote one cache file outside the folder: `w1_nq/__pycache__/val.cpython-313.pyc`. Nothing
   else outside `p2_nq/` was written, and there were no git changes.
4. `FREEZE.md` was written at 17:59Z and the single validation read ran at 18:01:51Z. One prose line in `FREEZE.md`
   was corrected before that read; the hashed JSON block did not change.

## Final rules
- S1: `im2.run`, identical to W1's `im_rule.run`, with `final_S1_params.json` and `ref_S1_v5_{NQ,ES}.csv`.
- S2: `s2_rule.run`, standalone pandas and numpy, matching the research simulator trade for trade (NQ 1,653, ES 957),
  with `final_S2_params.json` and `ref_S2_v5_{NQ,ES}.csv`.
- The truncation test left 20 of 20 random signals unchanged for each rule.

Putting S2 v5 on paper as an unpassed test is Rassam's call. No vault notes were written; `changes.md` has the line
for the lead to add.

Files: report.md, PASSES.md, FREEZE.md, versions.csv, changes.md.
