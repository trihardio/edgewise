# W2 crypto: hand-back (saved by the lead, 2026-12-22)

## Verdict
No new crypto rule passed, so nothing goes to the paper route from W2. 27 versions across 4 route-C families (budget
40). 2 finalists, both in F2; each got one validation read and both failed. Prereg sha256
`ae25e589dddf356f847bb5eebe503bfc4662f0906be69ff6e7b66f18370fb0d2` verified; 8 deviations in DEVIATIONS.md, each
written before the result it affects.

## Families
- **F1, noise-band trend days** (Zarattini/Aziz/Barbon rule, checked against the paper's own PDF text). BTC/ETH/SOL,
  1m, 10m, 15m and 30m marks, a US-open anchor, a stop entry and fixed 2R exits.
  - All 12 versions lose on design: -0.053 to -0.296R. Gross -0.05% to +0.02% a trade against a 0.14% round trip.
  - The best cells, picked after seeing the design data, still fail the bootstrap: mixed+fast bear +0.091R (413 trades,
    5th pct -0.133) and Mondays +0.058R (5th pct -0.017, 2x -0.032).
  - Cause: 24/7 crypto has no session open/close flow, so the moves do not continue.
- **F2, iron condors only when DVOL is rich against a forecast of next-week volatility.**
  - Design: V21 +0.076R (130 trades, PF 1.48, 2x +0.032) and V24 +0.106R (81 trades, 2x +0.064). Both beat both
    controls.
  - Validation: V21 -0.017R on 25 trades, V24 -0.167R on 4.
  - Cause: the IV-to-forecast ratio sits lower after 2022, so a threshold fixed on design data rarely fires. Next
    route: a trailing percentile of the ratio, as V36 uses for DVOL.
- **F3, Forced-Flow Book sizing** (sizes chosen on design trades only; the scoring window was read before, so this is
  in-sample).
  - Equal risk contribution: Listing Decay Short 0.26%, V36 condor 1%, Delisting Notice Short 0.25%.
  - Result: +58.0% at 1x vs +45.4% now; max drawdown -5.5% vs -8.7%; Monte Carlo 5th pct +25.3% vs +7.3%; 2x +34.6%
    vs +24.7%.
  - The main gain is that the 5% open-risk cap skips fewer trades (448 of 468 taken vs 308).
- **F4, own route: forecast-band breach on 15m decisions.** The band holds 82-83% of the time, as forecast. All 4
  versions still lose: -0.063 to -0.202R. A breach does not predict direction.

No finalist reaches grade B. Win rates: F1 18-29% against a 25-38% break-even. V21 71.5% against 63.0% in design, 64%
against 66% in validation.

## Calls (Part A, calls.md)
All 282 calls came in one tape (fast BTC bear every time): small and in-sample. Count days, not trades.
1. **Never trade watch-only rows.** 48 trades on retired ICT/Donchian lost -18.16R over 3 days; the whole crypto book
   is -5.33R. History agrees (ICT -0.142R in round 15).
2. **A call may miss confluences, never a gate or the trigger.** The 7 trades that broke this lost 7 of 7. But fired
   calls on these rules lose too, so the paper cannot show it. The history test was not run: the only rules with
   near-miss calls already lose when they fire.
3. **Keep intraday level limits off (D-175).** The +29.7R on shorts came from the same 7 days of a falling BTC;
   history shows -0.057R a plan, losing every year.
4. Order-block levels, hour of day, R:R and liquidity show no usable rule. A per-day call cap does not raise returns.
5. Tag each crypto row as "measured" or "unmeasured".

## Changes (changes.md)
- **Book sizing:** apply equal risk contribution only once V36's paper record reaches its promotion line (V36
  validation was +0.060R, 2x +0.008R).
- **Screener:** watch rows show no trade plan or Paper button.
- Ledger rows R16-1 to R16-4 are drafted.

## Faults
- The round 15 book used V36's 1x R in its 2x column; corrected, the current book's 2x falls from +26.2% to +24.7%.
- The SOL monthly archive zips are missing 5 days of 2022; filled from the daily zips.
- 48 paper trades were opened from watch rows, including a Donchian press whose own size test read "failed" at the
  time.

## For phase 2
`phase2.py` has `run_f1` and `run_f4`; parameters in `params/*.json`. The wiring check reproduces V01 exactly and
matches 593 of 604 V44 trades. Bars, warm-up and small-coin limits are listed in report.md. F2 needs Deribit option
prices for BTC/ETH, so it cannot run per coin.

Proofs: the F1 walker matches the round 15 W1 walker exactly on 706 trades, and both causality tests pass.

Files: report.md, calls.md, changes.md, PREREG.md, DEVIATIONS.md, phase2.py, params/, out/ (including
out/f3_V32_book_trades.csv). data/ is 246 MB of downloaded SOL bars.

Not checked: controls for F1/F4, since no version had a positive design mean before cell picking.
