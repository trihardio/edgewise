# Deviations and definitions added after PREREG.md (each written before the affected result was read)

1. 2026-12-13, before Part A ran: market entries fill at the first 1m bar WITH TRADES (quote volume > 0) at or after
   the entry minute (within 60 minutes), not at the archive's flat no-trade bar. Reason: the sanity table showed
   24-71% flat bars on delisting coins in 2022-2023 (out/sanity.csv); a flat no-trade bar's open is not a price anyone
   could trade at. Applies to every cell and version.

2. 2026-12-13, after Part A (curve read), before any Part B number: none.

3. 2026-12-13, after round 1 (design read for F1; validation read for F2-F5 as declared), before round 2 ran.
   Only V5 (F1 sell stop below the first-hour low) met the round 2 gate: design mean R +0.030 at 1x, +0.00003 at 2x
   (a knife edge: positive to the fifth decimal), PF 1.21. Round 2 versions on V5, design only (6, total 30 of 40):
   - R2-1: range = the first 5 launch minutes, the sell stop live from launch+5 min to launch+12 h.
   - R2-2: range = the first 30 launch minutes, live from launch+30 min to launch+12 h.
   - R2-3: V5 gated to regimes other than bull (bear + mixed), the gate chosen from V5's design table (bull -0.006R on
     64 trades, bear +0.19R on 16, mixed +0.016R on 18); reported gated and ungated.
   - R2-4: V5 with a 12 h time exit (launch + 12 h); the sell stop live from launch+60 min to launch+6 h, so a late
     fill still has hours to run.
   - R2-5: V5 with a 3R target.
   - R2-6: V5 with the managed exit (half at 1R, stop to entry).
   A finalist must then meet the full design rule (bootstrap 5th percentile > 0, PF >= 1.2, > 0 at 2x, both controls).
