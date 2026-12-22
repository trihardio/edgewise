# Round 16 W1: NASDAQ / index futures, low timeframe (1m, 10m, 15m, 30m decisions) — report

## Verdict
**Nothing passes the paper route; nothing reaches grade B.** 36 versions in 5 families (40 allowed), one finalist.
- **Finalist I1g3 — intraday momentum with noise bands (Zarattini, Aziz, Barbon), NQ + ES, 30-minute checks, no new
  entries after 15:00.** Design 2017-22: 2,472 trades, +0.107R, PF 1.23, +0.050R at 2x, bootstrap 5% +0.036, beats both
  controls. Validation 2023-26 (one read): 1,639 trades, **+0.075R**, PF 1.17, +0.048R at 2x, win 39.7% vs break-even
  36.0%, 416 trades a year, every year positive (+0.03 / +0.20 / +0.01 / +0.06), beats both controls (random -0.021R,
  shift -0.037R). It **fails 1 of 13 paper-route items: without its best 10 days the mean is -0.032R.** Grade B fails
  on PF (1.17 < 1.3), expectancy (0.075 < 0.15), drawdown at 1% risk (42% > 25%) and Monte Carlo dd95 (67% > 35%).
- **Powell Trades' 10 AM model (his NQ "silver bullet"): fails on design in every form.** Before costs it makes about
  0R (P1 gross +0.002R); his own filters make it worse (P1 -0.077R → P2 -0.130R); it is positive only in the 2022 bear
  tape (+0.37R) and negative in bull tape (-0.15R). The literal ICT Silver Bullet fails the same way (best S3 +0.013R,
  bootstrap 5% -0.120R).
- **Opening range break:** the 5-minute ORB's gross signal is real but small (+0.135R, the outside replication's
  +0.147R); NQ nets +0.133R, ES -0.074R (costs). The cost cap (kept lever) gives +0.104R but bootstrap 5% -0.005 and PF
  1.14: fails on design. **Market intraday momentum (own family): ~0R gross on 2017-22 futures; fails.**
- Route C held where the brief expected: on NQ the median round trip is 2-4% of risk (LIT AMD measured BTC/ETH 1m entries at 0.29-1.35R), so the
  question became "is there a gross signal?" Only the noise-band momentum and the ORB colour have one, and neither is
  large enough for grade B at 0.15R a trade. The paper-route item it fails (best-10-days) is the same fat-tail shape as
  the paper's own result (trend days carry it).

## Prereg and deviations
`PREREG.md` (sha256 `386b02f2bc9ab48315f2142789236c8113db5cc26dc6a12047d90e684effd78d`, written before any result).
`DEVIATIONS.md`: D1 holiday / half sessions not traded (from bar counts, before results); D2 P5 skips days without a
draw on liquidity (while coding); D3 ORB cost arithmetic added at the lead's request before R1 (no rule change); D4
S2 truncation note. One reading caveat: a 2018-only smoke run of 9 R1 versions was read before the full R1 (design data,
allowed; no choice depends on it).

## Data and method as run
- LSE 1m NQ and ES 2017-01-02..2026-12-11; sanity (`sanity_out.txt`): no bad OHLC / duplicates / non-positive prices /
  jumps > 40x median range; flat bars 12% in 2017 (overnight), < 2.5% from 2020. RTH bars complete on 2,475 of 2,565
  dates; 64 holiday Globex sessions (202-210 bars) and 21 half sessions not traded (D1).
- **Roll:** expiry-week jumps are 0.8-1.4% in 2023-26 (rates ~5%) but ~0.2% in 2017-21 (`lit_amd/lib.py` says
  1.2-1.4% without the date range). Every date in the expiry week (Mon-Fri of the third-Friday week, Mar/Jun/Sep/Dec)
  is dropped (195 dates); no rule holds across the 17:00 halt; regime closes back-adjusted at the roll break.
- Costs (lit_amd formula): NQ 0.25 pt + $2.25/$20 = **0.3625 pt a side**; ES 0.25 + $2.25/$50 = **0.295 pt a side**;
  2x reported everywhere. Fills: `lit_amd/sim.py` unchanged (next-open market fills, limits need a trade through by a
  tick, stop first on shared bars, targets need a trade through). F-IM's trailing exit runs in `im.py`, checked against
  sim.run with the trail off: 132 of 132 trades identical, P&L difference 1e-14 pt (`proof.json`).
- **Causality (truncation, `proof.py`):** P2 4/4, P4 4/4, S3 4/4, O1 4/4, O7 4/4, M2 4/4, M3 4/4, I1 4/4 (fill bar
  scrambled), S2 3/4 → the miss is the session calendar, not price (D4; recomputed with the calendar row: identical).
  The test caught one real lookahead in my first S1/S2 code (it required 50 window bars to exist); fixed before R1.
- Regime label (prior-day back-adjusted close vs SMA200 and the 30-day return): NQ 2017-26 bull 1,503 days, mixed 535,
  bear 327, none 200 (warm-up).

## Every version (design 2017-2022; validation read only for the finalist)
Rounds: R1 25 literal versions; R2 11 levers on each family's R1 pick (I1, O1, P1, S3, M3). Kept (+0.03R, enough
trades): only O1g4 (cost cap). No stack was run (a one-lever stack is O1g4 itself). Total **36**.
Per-year, per-instrument and fill-rate detail: `versions_table.md`, `out/r1_design.json`, `out/r2_design.json`.

| Version | Family | Trades | Days | Win | BE win | Mean R 1x | Gross R | Mean R 2x | PF | Boot 5% | Trades/yr | Bull / Mixed / Bear mean R |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| P1 | SB-P | 800 | 708 | 0.276 | 0.297 | -0.077 | +0.002 | -0.156 | 0.90 | -0.190 | 135 | -0.15 / +0.02 / +0.14 |
| P2 | SB-P | 533 | 472 | 0.266 | 0.303 | -0.130 | -0.050 | -0.211 | 0.83 | -0.263 | 90 | -0.19 / -0.05 / +0.01 |
| P3 | SB-P | 539 | 493 | 0.349 | 0.389 | -0.106 | -0.055 | -0.157 | 0.84 | -0.205 | 91 | -0.25 / +0.01 / +0.20 |
| P4 | SB-P | 542 | 428 | 0.177 | 0.227 | -0.259 | -0.096 | -0.422 | 0.73 | -0.418 | 91 | -0.35 / +0.21 / -0.37 |
| P5 | SB-P | 615 | 498 | 0.182 | 0.212 | -0.164 | -0.014 | -0.313 | 0.83 | -0.304 | 104 | -0.22 / +0.08 / -0.05 |
| P6 | SB-P | 541 | 472 | 0.216 | 0.253 | -0.120 | -0.040 | -0.200 | 0.81 | -0.233 | 91 | -0.16 / -0.01 / -0.11 |
| S1 | SB-S | 1009 | 982 | 0.245 | 0.271 | -0.104 | -0.028 | -0.180 | 0.87 | -0.203 | 170 | -0.09 / -0.06 / -0.12 |
| S2 | SB-S | 2994 | 1324 | 0.244 | 0.299 | -0.203 | -0.082 | -0.325 | 0.76 | -0.258 | 505 | -0.21 / -0.12 / -0.19 |
| S3 | SB-S | 295 | 295 | 0.414 | 0.408 | +0.013 | +0.054 | -0.027 | 1.02 | -0.120 | 50 | -0.02 / +0.12 / +0.07 |
| S4 | SB-S | 1020 | 996 | 0.338 | 0.370 | -0.090 | -0.015 | -0.165 | 0.87 | -0.161 | 172 | -0.12 / -0.04 / -0.04 |
| I1 | IM | 2598 | 978 | 0.371 | 0.324 | +0.104 | +0.160 | +0.048 | 1.23 | +0.035 | 438 | +0.08 / +0.23 / +0.10 |
| I2 | IM | 3562 | 1033 | 0.321 | 0.299 | +0.041 | +0.095 | -0.014 | 1.11 | -0.008 | 601 | +0.03 / +0.15 / +0.04 |
| I3 | IM | 4345 | 1053 | 0.301 | 0.288 | +0.022 | +0.076 | -0.032 | 1.07 | -0.017 | 733 | +0.02 / +0.12 / +0.00 |
| I4 | IM | 18042 | 1115 | 0.213 | 0.277 | -0.040 | +0.014 | -0.094 | 0.71 | -0.050 | 3042 | -0.04 / -0.00 / -0.02 |
| O1 | ORB | 2698 | 1365 | 0.229 | 0.223 | +0.030 | +0.135 | -0.074 | 1.04 | -0.063 | 455 | +0.03 / +0.07 / +0.15 |
| O2 | ORB | 2548 | 1340 | 0.136 | 0.154 | -0.131 | +0.018 | -0.279 | 0.87 | -0.247 | 430 | -0.12 / -0.07 / +0.11 |
| O3 | ORB | 2636 | 1362 | 0.145 | 0.143 | +0.014 | +0.195 | -0.167 | 1.01 | -0.105 | 444 | +0.17 / -0.02 / +0.00 |
| O4 | ORB | 2686 | 1363 | 0.274 | 0.280 | -0.025 | +0.054 | -0.103 | 0.97 | -0.104 | 453 | -0.04 / +0.07 / +0.03 |
| O5 | ORB | 2694 | 1363 | 0.300 | 0.310 | -0.033 | +0.039 | -0.105 | 0.95 | -0.104 | 454 | -0.05 / -0.00 / +0.09 |
| O6 | ORB | 2708 | 1365 | 0.363 | 0.365 | -0.006 | +0.051 | -0.062 | 0.99 | -0.069 | 456 | -0.04 / +0.07 / +0.06 |
| O7 | ORB | 2387 | 1291 | 0.159 | 0.162 | -0.022 | +0.127 | -0.171 | 0.98 | -0.142 | 402 | -0.08 / +0.11 / +0.27 |
| M1 | MIM | 1757 | 884 | 0.480 | 0.483 | -0.003 | +0.043 | -0.050 | 0.99 | -0.041 | 298 | -0.00 / +0.04 / +0.03 |
| M2 | MIM | 878 | 551 | 0.468 | 0.486 | -0.019 | +0.026 | -0.064 | 0.93 | -0.068 | 149 | -0.07 / +0.05 / +0.06 |
| M3 | MIM | 527 | 320 | 0.459 | 0.457 | +0.003 | +0.050 | -0.044 | 1.01 | -0.082 | 90 | -0.03 / +0.04 / +0.07 |
| M4 | MIM | 1760 | 884 | 0.463 | 0.506 | -0.031 | +0.015 | -0.078 | 0.84 | -0.056 | 299 | -0.03 / -0.01 / +0.04 |
| I1g1 | IM | 1758 | 717 | 0.375 | 0.337 | +0.077 | +0.136 | +0.018 | 1.18 | -0.001 | 297 | +0.07 / +0.23 / -0.14 |
| I1g3 | IM | 2472 | 961 | 0.364 | 0.317 | +0.107 | +0.163 | +0.050 | 1.23 | +0.036 | 417 | +0.09 / +0.23 / +0.10 |
| O1g4 | ORB | 1698 | 1197 | 0.250 | 0.227 | +0.104 | +0.149 | +0.060 | 1.14 | -0.005 | 286 | +0.14 / +0.10 / +0.14 |
| O1g1 | ORB | 1837 | 1064 | 0.234 | 0.232 | +0.008 | +0.117 | -0.101 | 1.01 | -0.102 | 310 | +0.06 / +0.07 / -0.02 |
| O1g5 | ORB | 2698 | 1365 | 0.292 | 0.300 | -0.028 | +0.076 | -0.133 | 0.96 | -0.092 | 455 | -0.01 / -0.02 / +0.03 |
| P1g1 | SB-P | 615 | 585 | 0.286 | 0.307 | -0.074 | +0.005 | -0.153 | 0.90 | -0.198 | 104 | -0.13 / +0.02 / +0.06 |
| P1g3 | SB-P | 608 | 552 | 0.271 | 0.290 | -0.071 | +0.012 | -0.153 | 0.91 | -0.200 | 103 | -0.14 / +0.18 / -0.06 |
| P1g5 | SB-P | 883 | 766 | 0.333 | 0.373 | -0.113 | -0.039 | -0.187 | 0.84 | -0.190 | 149 | -0.11 / -0.01 / -0.08 |
| S3g1 | SB-S | 188 | 188 | 0.404 | 0.457 | -0.112 | -0.072 | -0.152 | 0.81 | -0.254 | 32 | -0.20 / +0.12 / -0.40 |
| S3g4 | SB-S | 280 | 280 | 0.414 | 0.413 | +0.003 | +0.038 | -0.032 | 1.01 | -0.137 | 47 | -0.06 / +0.12 / +0.07 |
| M3g1 | MIM | 372 | 236 | 0.454 | 0.464 | -0.011 | +0.038 | -0.059 | 0.96 | -0.092 | 63 | -0.10 / +0.04 / +0.19 |

R1 picks (highest design mean R with >= 100 trades): I1, O1, P1, S3, M3. Levers chosen on R1 design numbers only:
I1 → G1 regime agree (mixed tape +0.23R vs bull +0.08R suggested counter-trend entries fade), G3 no entries after 15:00
(late entries have little runway against two fills); O1 → G4 cost cap (D3: ES costs 8-28% of risk; ES -0.074R vs NQ
+0.133R), G1, G5 3R target (10R hit 67 of 2,698); P1 → G1 (bear +0.14 / bull -0.15), G3 triggers 10:00-10:29 only
(the model is about the first move after the open), G5 fixed 2R (DOL targets far for a 14:00 flat); S3 → G1, G4;
M3 → G1. MIM got one lever and SB-S two: their gross edge (<= 0.05R) cannot reach +0.15R net whatever the filter.

## Finalist I1g3 (F-IM): every number
| | Design 2017-22 | Validation 2023-26 |
|---|---|---|
| Trades / days / a year | 2,472 / 961 / 417 | 1,639 / 635 / 416 |
| Mean R 1x / 2x | +0.107 / +0.050 | **+0.075 / +0.048** |
| Gross mean R | +0.163 | +0.103 |
| PF 1x / 2x | 1.23 / 1.10 | 1.17 / 1.10 |
| Win rate / break-even win | 36.4% / 31.7% | 39.7% / 36.0% |
| Avg win / avg loss / worst | +1.55R / -0.72R / -6.7R | +1.29R / -0.73R / -6.7R |
| By instrument | NQ 1,301 +0.109, ES 1,297 +0.099 (I1) | NQ 797 **+0.104**, ES 842 +0.048 |
| Per year | -0.05 / +0.37 / -0.04 / +0.17 / +0.11 / +0.10 | +0.028 / +0.203 / +0.009 / +0.056 |
| Regime bull / mixed / bear | +0.086 (1,220) / +0.227 (528) / +0.099 (397) | +0.074 (1,144) / +0.046 (384) / +0.189 (111) |
| Controls random / shift | -0.020 / -0.004 | -0.021 / -0.037 |
| Without best instrument / best 10 days | - | +0.048 / **-0.032** |
| Bootstrap mean R 5/50/95 | +0.036 / +0.105 / +0.181 | -0.008 / +0.074 / +0.161 |
| MC max DD at 0.25% (5/50/95) | 8.8 / 13.7 / 22.5% | 7.9 / 12.9 / 23.2% |
| MC max DD at 1% (5/50/95) | 31.7 / 45.8 / 66.1% | 28.9 / 43.8 / 67.1% |
| P(-5R before +5R) | 0.50 | 0.52 |
| Paper's own metric: % a year at 1x notional | NQ +4 / +31 / -2 / +10 / +4 / +22; ES -6 / +17 / -2 / +3 / +6 / +15 | NQ +8.2 / +9.1 / +12.6 / +6.3; ES +3.3 / +1.1 / +3.0 / -0.8 |

Demo account (100,000 USD, `config/risk.yaml` limits, `round3.demo`), validation:
0.25% risk: +32.4% (2x costs +18.2%), max DD 12.1% (14.6%), 1,637 trades taken. 1% risk: halted by the 15% drawdown
rule after 69 trades at -11.8% (2x -13.6%). At 1% the R stream's variance is too large for the house limits.

**Paper-route verdict (13 items):** design 6/6; validation: >= 30 trades yes, mean > 0 yes, 2x > 0 yes, PF >= 1.1 yes,
**without best instrument / best 10 days: no (-0.032R)**, beats random yes, 3 of 4 years yes → **fails (12/13)**.
**Grade-B read:** 100 trades yes; PF 1.3 no (1.17); drawdown <= 25% at 1% no (42%); +0.15R no (+0.075); OOS/IS >= 0.5
yes (0.71); 2x costs > 0 yes; MC dd95 <= 35% no (67%). **Not grade B.** `grade.py` grades engine result files; this
trade list is not one, so the official letter was not computed (stated, not guessed).
Choice note: I1 (+0.104R design, bootstrap 5% +0.035) and I1g3 (+0.107R, +0.036) are almost the same rule; the
prereg ranks by bootstrap 5% so I1g3 was read. I1's validation was not read (one read per finalist).

### The exact rule (deterministic over 1m bars)
`im_rule.py → run(params, bars_1m, start, end)`, standalone (pandas + numpy). Session 09:30-16:00 New York. O = 09:30
open; Cp = prior session close; sigma(m) = mean over the prior 14 sessions of |close(m)/O - 1|; UB = max(O, Cp)(1 +
sigma), LB = min(O, Cp)(1 - sigma); VWAP from 09:30. At 10:00, 10:30, ..., 15:30 (decision = close of the bar ending
then): flat → long above UB / short below LB (entries only up to 15:00); long → exit (or reverse) below LB, exit below
max(UB, VWAP); short mirror; fills at the next bar's open; flat at 16:00. 1R = O x sigma at the decision. Not traded:
CME expiry weeks, sessions with < 300 bars, the first 14 sessions.
**Wiring proof:** `wiring_check.py`: the standalone function reproduces the research trades exactly (NQ 2,042 of 2,042,
ES 2,069 of 2,069: same times, sides, entries, exits, R). Reference lists for a module test: `ref_I1g3_NQ.csv`,
`ref_I1g3_ES.csv` (entry time, side, entry, initial trailing stop, target = none, exit time, exit price, R, the band
values at entry).
**What a paper module like `lit_nq.py` needs:** the LSE `futures/NASDAQ100` (and the S&P 500 contract for ES) 1m
bars of the session plus the 14 sessions before it (the band needs them; LIT NQ keeps only one session); the CME
expiry-week calendar and the exchange's session calendar (not the day's bar count, D4); one ledger row per trade with
the band values; judged the evening after like LIT NQ (every trade ends by 16:00). Size from 1R = O x sigma, not from a
price stop: the loss can exceed 1R (worst -6.7R) because exits are only checked every 30 minutes, as in the paper.

## Families that failed: the cause in one line, and the next route
- **F-SB-P Powell 10 AM:** the 10:00-open retest has no direction before costs (gross +0.002R); its sign is the day's
  tape (bear +0.14R, bull -0.15R) and his filters remove good days, not bad ones. His own words name the missing input:
  "You should have a bias". Next route: not more filters; put the model's entries under a measured daily bias, which
  this repo has only measured as a coin flip (D-072, D-176), so the honest next step is no further NQ work on it.
- **F-SB-S ICT Silver Bullet:** FVG retrace limits fill the losers (fill 57-84%, gross -0.08 to +0.05R). Next route:
  none on price alone; needs order-flow data not on disk.
- **F-ORB:** a real colour-of-the-first-bar signal (+0.135R gross, NQ +0.133R net) that is too noisy for the design
  bootstrap (O1g4 5% at -0.005, PF 1.14). Next route: NQ only (cost share 2-4%), as an unpassed paper test, or as the
  same "opening drive" information inside F-IM rather than a separate rule.
- **F-MIM (own, market intraday momentum):** the last-half-hour effect is ~+0.04R gross on 2017-22 NQ/ES with A30
  stops; costs are not the cause (NQ 0.02R). Next route: none; the published effect is not visible in these years.

## For phase 2
All candidates run as `phase2.run(params, bars_1m, start, end)` (`phase2.py`; parameter dicts in
`phase2_params.json`). No symbol or path is hard-coded; `session_open` (New York clock) moves every rule time with it; `tick`,
`cost_side` or `cost_frac`, `roll_weeks` are parameters.
| Candidate | Status | Function | Bars it needs | Warm-up | Cash-session assumptions |
|---|---|---|---|---|---|
| I1g3 F-IM | finalist, fails 1/13 | `im_rule.run` (also via `phase2.run`) | 1m (the band is per minute and checks use the bar ending at :00/:30; it would run on 5m or 15m bars with 30-minute checks only if the band is rebuilt per 5/15-minute bar: not tested) | 15 sessions | the 09:30 open, the prior 16:00 close for the gap adjustment, VWAP reset at the open, flat at 16:00 |
| O1g4 F-ORB | best ORB, fails design | `phase2.run` | 1m (a 5m opening bar; would run on 5m bars) | 15 sessions (ADR14) | the opening range starts at the session open; flat at session end |
| S3 F-SB-S | best Silver Bullet, fails design | `phase2.run` | 1m (sweep on 1m, FVG on 5m) | 1 hour | windows 03:00 / 10:00 / 14:00 New York are cash-session clock times |
| P1g3 F-SB-P | best Powell, fails design | `phase2.run` | 1m (two 1m closes + a 5m close) | 15 sessions (ADR14) | K = the 10:00 open (the 4-hour candle of the 18:00 futures day); targets use the 09:30-10:00 range, the 18:00-09:30 overnight range and the prior session's range |
| M3 F-MIM | best MIM, fails design | `phase2.run` | 1m (15:29 decision; would run on 30m bars) | 15 sessions | prior session close, last half-hour of a session that ends |
Adapter self-check (`phase2.py` main, NQ design): O1g4 1,194 / 1,194, S3 295 / 295, P1g3 608 / 608, M3 259 / 259
trades, R identical. A 24-hour market has no session open, close, gap or VWAP reset: the port must choose the session
(most naturally the US cash hours, since crypto trades with US equities); every family above assumes one.

## What could not be tested
PPI dates (not on disk; Powell's PPI filter not applied); his discretionary bias and "clean vs chop" read; the
rejection-block entry only in its literal form (E3); the paper's 2% volatility-target sizing in dollars (R-based demo
instead); the journal versions of Gao et al. and Baltussen et al. (paywalled; rule forms from abstracts); 2017-2020
validation of anything (the split is fixed). The validation years were read by LIT AMD for another NQ rule.

## Faults and data notes found
1. Lookahead in my first Silver Bullet code (a window-length check), caught by the truncation test, fixed before R1.
2. `lit_amd/lib.py` states NQ rolls with a 1.2-1.4% gap: true for 2023-26 only; 2017-21 roll jumps were ~0.2%.
3. The LSE continuous series includes Globex sessions on US cash holidays (202-210 RTH bars) and 13:15 half days:
   any RTH rule must drop them (D1).
4. A cost-cap helper priced costs at 0 under fractional costs (phase-2 path only); fixed, research numbers unchanged
   (adapter check identical).
5. The scout reported the Zarattini PDFs unreadable: open copies at the University of St. Gallen repository read fine
   (`SOURCE.md` §3, §4).
6. 1% risk is not usable for any LTF NQ rule here: 400+ trades a year at a 0.07-0.1R edge hits the 15% halt first.
