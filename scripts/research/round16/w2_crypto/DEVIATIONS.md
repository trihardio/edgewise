# Deviations from PREREG.md (each written before the affected result was read)

1. (2026-12-22, before any F1 result) F1 entry condition: a long needs the decision close above max(UB, VWAP), a short
   below min(LB, VWAP) (V06: above UB / below LB). Reason: with the paper's trailing rule a position entered at a mark
   where the close is beyond the band but on the wrong side of VWAP would be closed at the same mark; the paper's
   figures show entries only when both hold. Reversal at a mark happens when the close is beyond the opposite trailing
   level.
2. (2026-12-22, before any F1 result) Data: SOLUSDT 1m from data.binance.vision; the 2022-02 and 2022-03 monthly zips
   miss 2022-02-26..28 and 2022-04-01..02, filled from the daily zips (gap check 0 after). BTC/ETH: round 13 cache.
   Bars with zero quote volume are kept as price bars (VWAP weight 0); missing minutes are forward-filled flat bars.
3. (2026-12-22, before any F2 result) F2 2x costs: round 14's `x2` rows exist only for Friday entries. For Friday
   entries the real `x2` row is used; for other days the 2x pnl = base pnl - drag x credit, drag = the per-coin,
   per-combo median of (pnl_base - pnl_x2) / credit on matched Friday entries of the design period.
4. (2026-12-22, before any F2 result) F2 forecast: realised vol from Deribit perp hourly opens (round 14 cache),
   24h windows ending at the 08:00 UTC decision; features log RV over the last 1, 7 and 30 days; target log RV of the
   next 7 days (28 days for V26); OLS fitted on decisions whose target window ends before 2023-01-01, per coin.
5. (2026-12-22, after the F1 round 1 design table, before any validation read) F1 round 2 not run. Every round 1
   version has a design gross mean of -0.050% to +0.018% a trade against a 0.14% round trip (V01 -0.008%), so no
   refinement in the pre-registered list (regime gate, side, cost gate, break-even) can close the gap; running them
   would be a search on noise (F6). The 4 round 2 versions are not spent. F1 has no finalist.
5b. (2026-12-22, amends 5, before any validation read) After deviation 5 the design cells of V01 by regime x fast and
   by weekday were read (written in report.md). Two round 2 versions are run after all, on V01's design trades only:
   V13 = V01 gated to the design cell mixed + fast bear (the pre-registered round 2 item (a); +0.091R on 413 design
   trades), V14 = V01 on Monday UTC sessions only (the lead's SOURCES.md pick 3, "Sunday evening to Monday" gate from a
   practitioner blog; its design cell was SEEN before this version was declared: +0.058R on 1,242 trades). Both are
   best-of-13-cells picks and are labelled so; they count as 2 versions. Validation is read once per finalist.
6. (2026-12-22, after the F2 design table, before any validation read) F2 finalists chosen on design: V21 (daily
   decision) and V24 (Fridays), the two versions that meet every design item of the pass rule. V25 met them too but
   its trades are a subset of V36's (Fridays with DVOL >= its 365-day median), so it is V36 with one more filter, not
   a new rule (F10 overlap); it is reported, not a finalist. F1 and F4 finalists, if any, share the 3 slots.
7. (2026-12-22, after the F4 round 1 design table, before any validation read) F4 round 2 not run: design gross
   -0.070% to +0.032% a trade against a 0.14% round trip; band coverage on design 82-83% (the forecast works, the
   breach has no follow-through). F4 has no finalist.
8. (2026-12-22, after the F3 1x/2x table, before any change of choice) The round 15 book used V36's 1x R in its 2x
   book (stated in book.py). F3 re-scores the 2x column with V36's real 2x R: round 14 engine M `x2` rows of
   IC|0.3|0.1|7|hold matched on coin and entry (every V36 trade is a Friday entry, so each has an x2 row). The 1x
   numbers and the sizing choices do not change.
