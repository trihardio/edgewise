# Phase 2 index futures: what the lead could wire (each with its measured effect and where the evidence comes from)

Putting any unpassed rule on paper is Rassam's call, not this worker's. Neither final version passes the paper route
(D-188) and neither reaches grade B.

1. **S2 v5: opening-range break + cost cap + first-bar body filter (`s2_rule.run`, `final_S2_params.json`,
   `ref_S2_v5_NQ.csv` 1,653 trades, `ref_S2_v5_ES.csv` 957 trades).** Label: candidate, not a finalist.
   - The one change that counted: skip the day when the first 5-minute bar's |close - open| < 0.25 x its high - low.
   - Evidence: chosen on the choose half (in-sample: +3.38% -> +8.03% a year at 0.25%), confirmed on the check half
     (in-sample design: +10.63% -> +14.72%), then **out of sample on validation 2023-26: mean R +0.007 -> +0.053, PF
     1.009 -> 1.069, demo -1.42% -> +3.41% a year (max drawdown 15.1% halted -> 14.6%), trades a year 378 -> 308.**
   - Still fails 2 of 13 paper-route items (PF 1.069 < 1.1; without best instrument -0.052R, without best 10 days
     -0.080R). ES loses on validation (-0.052R), NQ earns (+0.129R); NQ-only was seen on validation by W1 and would cut
     ~31% of trades, so it is not proposed.
   - What a paper module needs: the 09:30-09:34 New York 1m bars of the session plus 14 prior sessions (ADR14 warm-up
     only gates tradable days), the CME expiry-week calendar, a market order at 09:35, a stop one tick beyond the first
     5-minute range, a 10R target, flat at 16:00. Costs as tested: NQ 0.3625 pt, ES 0.295 pt a fill.
   - A wiring test can replay `ref_S2_v5_*.csv` (entry time, side, entry, stop, target, exit time, exit, R).

2. **S1 v5 = W1's I1g3, unchanged.** No pass counted, so there is nothing new to wire. W1's `changes.md` stands
   (paper as an unpassed test at 0.25% is Rassam's call). `ref_S1_v5_*.csv` = W1's `ref_I1g3_*.csv` trade for trade.

3. **Do not wire** any of the 41 candidates that did not count (42 run, 1 counted) (`versions.csv`, `PASSES.md`): each either failed its
   check half or was never the pick. In particular, half-size shorts, targets (2R / 3R), the entry buffer and the gap
   weight for S1, and vol-target sizing, mixed-regime half size and ES half size for S2 all lowered the check-half return.

4. **Vault (for the lead to write; this worker writes no vault notes):** one line in the futures / NQ research notes:
   "Round 16 phase 2: five passes on I1g3 found no change that held on the check half; the opening-range body filter
   (skip first bars with body < 25% of range) lifted O1g4 on validation from +0.007R to +0.053R but it still fails the
   paper route." Failure cause for the ledger: residual edges sit in a few trend days, so slice-level refinements learned
   on one half are noise on the other.
