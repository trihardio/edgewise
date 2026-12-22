# Round 16 W1: deviations from PREREG.md (each written before the affected result was read)

## D1 · Holiday and half sessions (2026-12-22, from the grid build, before any backtest)
- **Seen:** 90 of 2,565 RTH dates have < 380 1m bars: 64 with 202-210 bars (US cash holidays where CME trades until
  13:00 New York: MLK, Presidents, Memorial, Independence, Labor, Thanksgiving days), 21 with 225 (13:15 half sessions:
  July 3, Black Friday, Christmas Eve) and 4 with 376-377 (March 2020 limit halts).
- **Changed:** dates with fewer than 300 RTH bars are not traded (they are not full cash sessions; every rule here is
  timed on the cash session). They still count in look-backs (ADR14, sigma, A30, regime) as the bars they have.
- **Why it is not tuning:** decided from bar counts only, before any result; it removes 85 dates spread over all years.

## D2 · P5 without a draw on liquidity (2026-12-22, while coding, before any backtest)
- PREREG's P5 sizes the stop from the distance to the target (1:5) but did not say what to do when no untaken draw on
  liquidity exists (the other versions then use 5R). **Changed:** P5 skips those days (a stop sized from a target that
  does not exist has no meaning). Decided while coding, before any result.

## D3 · Cost arithmetic for F-ORB, added at the lead's request (2026-12-22, before any R1 result; no rule change)
An outside replication (scout `s1_sources/SOURCES.md` §2) reports the 5-minute ORB on NQ at gross +0.147R, net 0.002R.
The round trip here is 0.725 pt on NQ and 0.59 pt on ES. Median opening-range height on tradable days 2017-26 (from
bars only, no trade result): NQ 21.3 / 41.3 / 53.8 / 61.3 / 79.5 pt for 1 / 5 / 10 / 15 / 30 minutes, ES 4.3 / 7.8 / 9.8 /
11.3 / 14.8 pt. Round trip / OR height: NQ 0.034 / 0.018 / 0.013 / 0.012 / 0.009, ES 0.139 / 0.076 / 0.061 / 0.052 /
0.040. Form A's risk is the distance from the decision close to the range's far end, about half the height or less, so
cost per trade is roughly 2-7% of risk on NQ and 8-28% on ES (Form B: 0.037 R on NQ and 0.135 R on ES at the median
0.1 x ADR14 stop). Expectation set before the run: a signal near +0.15R gross survives on NQ, is cut by up to a fifth
on ES 1-5 minute ranges. Every version is reported at 1x and 2x and per instrument.

## D4 · Truncation test result for S2 (2026-12-22, from proof.py, before R1)
3 of 4 S2 samples came back. The failing one is a 03:00-window signal (2021-09-07 03:29 New York): the cut bars hold no
cash session yet for that date, so the day grid (built from RTH bars) has no row and the generator does not visit it.
That is the session calendar (known in advance from the exchange calendar), not a price lookahead; the same signal
recomputed with the full day's calendar row present matches. A paper module must take the trading-day calendar from the
exchange calendar, not from the day's bars. Separately the truncation test caught a real lookahead in the first S1/S2
code (a "window has >= 50 bars" check); fixed before any R1 run.
