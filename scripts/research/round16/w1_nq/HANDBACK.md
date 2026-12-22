# W1 NQ/ES low timeframe: hand-back (saved by the lead, 2026-12-22)

## Verdict: nothing passes the paper route and nothing reaches grade B
36 of the 40 allowed versions across 5 families. One finalist went to validation.

**Finalist I1g3: Zarattini/Aziz/Barbon noise-band intraday momentum.** NQ and ES pooled, a check every 30 minutes, no
new entries after 15:00.

| | Design 2017-22 | Validation 2023-26 (one read) |
|---|---|---|
| Trades | 2,472 | 1,639 (416 a year) |
| Mean R | +0.107 | +0.075 |
| At 2x costs | +0.050 | +0.048 |
| PF | 1.23 | 1.17 |
| Bootstrap 5th percentile | +0.036 | not required |
| Win rate / break-even win rate | 36.4% / 31.7% | 39.7% / 36.0% |

- Validation positive in every year: +0.03, +0.20, +0.01, +0.06.
- Beat both controls: random -0.021, shift -0.037.
- Fails 1 of the 13 paper-route items: without its best 10 days the mean is -0.032R.
- Grade B: no. PF 1.17 (needs 1.3), mean +0.075R (needs 0.15), drawdown 42% at 1% risk (cap 25%), Monte Carlo dd95
  67% (cap 35%).
- Demo account at 0.25% risk: +32.4% over 2023-26, max drawdown 12.1%. At 1% risk it hits the 15% drawdown halt after
  69 trades.

Lead's check (2026-12-22, from `ref_I1g3_NQ.csv` + `ref_I1g3_ES.csv`): design 2,472 trades +0.107R, 36.4% wins, PF
1.23; validation 1,639 trades +0.075R, 39.7%, PF 1.17; years +0.028 / +0.203 / +0.009 / +0.056; without the best 10
days -0.032R (those 10 days hold 175.9R of the 123.5R total); validation NQ +0.104R (797), ES +0.048R (842). All match.

## Powell's rule as verified
His NASDAQ setup is the "10 AM key open" model; no Powell source found calls it a "silver bullet". From his "The
OFFICIAL 10am Trading Guide" transcript plus four other videos:
- Mark the 10:00 open (the open of the 4-hour candle).
- The first move away from it is the manipulation (two points is "not a manipulation").
- Wait for two 1m closes and a 5m close back through the open, then a limit order at the open.
- Stop above the manipulation high, target the nearest draw on liquidity, at least 1:5.
- At most two losses a day.
- Skip Mondays, skip days after a big London/Asia move, skip FOMC days, only trade when ES moves with NQ.
The size threshold, the 11:00 order expiry and the 14:00 flat are inferences, marked "(unverified)" in `SOURCE.md`.

**Powell's model fails on design.** Before costs about 0R (+0.002R gross); after costs P1 -0.077R. His own filters
make it worse: -0.130R. Positive only in bear tape (2022 +0.37R). The literal ICT Silver Bullet also fails; best
version +0.013R with a negative bootstrap 5th percentile.

## Other families
- ORB: the signal is real but too small. Gross +0.135R; net NQ +0.133R, ES -0.074R. With the cost cap +0.104R but
  fails the bootstrap (-0.005) and PF (1.14).
- Market intraday momentum (own family): about 0R gross.

## Changes for the lead (`changes.md`)
- Putting I1g3 on paper as an unpassed test at 0.25%, as was done for LIT NQ, is Rassam's call.
- NQ-only looks stronger (+0.104R vs ES +0.048R), but that was seen on validation: in-sample. Do not pick it from
  this report.
- Vault notes to add for Silver Bullet, Powell and noise-band momentum.

## Faults found
1. A lookahead in its own first Silver Bullet code, caught by the truncation test and fixed before any results.
2. `lit_amd/lib.py` says NQ rolls with a 1.2-1.4% jump; that holds only for 2023-26 (about 0.2% in 2017-21).
3. The LSE series includes Globex sessions on US holidays and half days; not traded.
4. The Zarattini PDFs are readable at the St. Gallen repository, contrary to the scout's note.
5. PPI dates are not on disk, so Powell's PPI filter was not applied.

## Checks that passed
- The trailing-exit loop gives the same 132 trades as `sim.py` when the trail is off.
- The standalone `im_rule.run` reproduces all 2,042 NQ and 2,069 ES research trades exactly.

## Phase 2
Each candidate (I1g3, O1g4, S3, P1g3, M3) is callable as `phase2.run(params, bars_1m, start, end)`; parameter dicts in
`phase2_params.json`. Session times are parameters on the New York clock; on NQ design data it returns the research
trades exactly. All need 1m bars and assume a cash-session open and close (report.md, "For phase 2").

Files: report.md, changes.md, SOURCE.md, PREREG.md (sha256 386b02f2...d78d), DEVIATIONS.md, versions_table.md,
im_rule.py, ref_I1g3_NQ.csv, ref_I1g3_ES.csv, phase2.py.

Not checked: the official `grade.py` letter (it grades engine result files, not trade lists).
