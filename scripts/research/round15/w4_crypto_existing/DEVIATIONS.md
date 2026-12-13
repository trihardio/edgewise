# Deviations and notes (W4 round 15)

1. 2026-12-13, ICT round 2: the parent-trade post-filter table that selects the vol multiple (design) was printed beside the
   validation numbers of the same post-filter before I6 was run (a screen output, not a choice input). The choice rule is
   design-only, was stated in PREREG_ADDENDUM_1.md before the engine run, and the multiple chosen (20) is the design maximum
   among {6, 12, 20}. A reader should still treat I6 as having seen its validation parent numbers.
2. The 2x-cost mean is the mean of the 2x run's own trades in the same selection (the 2x run can open different trades
   because positions end at different bars), not a per-trade twin. Funding convention: the round 10 one (funding paid
   doubles, funding received unchanged).
3. Daily rules run on Binance SPOT daily bars (to reach the 2018-19 design bear episodes) with perp-style costs and real
   perp funding where a funding file starts before the trade, else flat 0.01% / 8h (round 2 convention). ICT runs on perp bars.
4. Data end: perp 1h 2026-10-31 23:00 UTC; daily runs cut at the same date. The live stretch 2026-11..12 is not in any
   daily/hourly run here (the swing/LDS/DNS book reads decisions to 2026-12-11 from round 14.5's pools).
5. PREREG_ADDENDUM_1.md says "all 21 cells negative" for ICT v2; the correct count is 18 (3 shared labels x 2 sides, fast-bear
   on/off x 2 sides, 4 UTC blocks x 2 sides). The statement itself (every cell negative in design) is unchanged; the addendum is
   not edited because its hash was recorded.
6. The ICT demo (whole window) shows -100%: 122,052 trades at -0.14R. Reported as ruin, not as a number to compare.
