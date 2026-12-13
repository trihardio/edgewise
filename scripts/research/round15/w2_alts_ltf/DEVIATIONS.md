# Deviations from PREREG.md (each written before the affected result was computed)

- D1 (2026-12-13, round 2): F1 gap threshold g >= 1.2% (prereg 0.6%) for V25/V26. Not in the prereg's list of round 2
  moves. Reason: round 1 F1 gross catch-up was about +0.2% a trade against 0.30% costs (List F 4); a larger gap is the
  direct test of "trade only where the expected move is several times the round trip" (4x). Chosen from the
  mechanism, not from a gap-size table (none was computed).
- D2 (2026-12-13, round 2): V27 = V02 long side only. Not in the prereg's move list; chosen AFTER seeing the design
  side split (V02 long +0.026R n 3777, short -0.337R n 1243), so it is a design-fitted choice and is reported as such.
  Mechanism offered after the fact: alts fall faster than BTC on BTC drops (asymmetric transmission), so a "laggard"
  on a down impulse is usually a coin with its own bid, not a coin about to catch down.
- D3 (2026-12-13): F3 trade-list `reason` marks an unfilled limit order as a stop (cosmetic, only the stop% column of
  V14; R and fills are right).
