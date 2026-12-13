# Deviations from PREREG.md (each written before the affected result was seen)

1. **Controls only where they can change a verdict** (2026-12-13, before any round 1 result was seen). The machine is
   oversubscribed (8 GB RAM, 13.0 of 14.3 GB swap in use by other workstreams; a single walk took 40-150 ms instead
   of microseconds). Controls (a) and (b), 200 draws each, are computed for every version that passes all OTHER
   design checks (trades, mean R, bootstrap 5th pct, PF, 2x costs), for every finalist, and for any version read in
   validation. A version that fails another check fails the design rule whatever its controls show, so no verdict
   changes. The report marks the skipped control cells "not run (failed earlier check)".
2. **Feature storage in float32** for the non-price columns (ret30, ret60, atr, zoi*, zsh*, fast) to cut memory
   (`feat_slim.py`); prices used for orders (close, range high/low) stay float64. Effect: a threshold comparison can
   flip only when a value sits within about 1e-7 relative of its threshold.
3. **Split-restricted loading**: design runs load bars and features up to 2023-01-04 only, validation runs from
   2022-12-31 on (memory). A design signal's control (b) shifted past 2023-01-04 is dropped from that draw.
4. **Round 2 gets one extra step, (e) wide stop** (written after round 1 and the design-only diagnostic
   `diag.py` / `out/diag_round1.json`, before any round 2 result). Round 1: 19 of 20 versions negative on design;
   only V13 qualifies as a round 2 candidate under the prereg rule. The diagnostic shows why many lose: after the
   events the 0.75 x ATR stop (ATR = 24-hour average) is inside the noise; 54-69% of signals see an adverse move
   beyond 1 S within 4 hours against 50% for any 5-minute decision, while the 240-minute gross drift after several
   signals is positive. Step (e): S = max(1.5 x atr, 0.60%), target 2R, same hold, applied to the round 1 market
   versions whose 240-minute signed gross drift beats the unconditional drift in BOTH coins (V04, V10, V13, V17,
   V19). Five versions, counted in the 40. Chosen on design data only; it is a refinement of losers and is flagged as
   such (List F6, F7 risk).
