# Round 16 phase 2, index futures (NQ + ES): five refinement passes on I1g3 and O1g4 (report)

## Verdict
- **S1 = I1g3 (noise-band intraday momentum): 0 of 5 passes counted. v5 = v0.** On validation v5 is W1's I1g3
  unchanged: 1,639 trades, +0.075R, PF 1.17, demo +7.38% a year at 0.25% risk (max drawdown 12.1%). Every pick that
  lifted the choose half lost return on the check half. v5 is not worse than v0 on validation: it is the same rule.
- **S2 = O1g4 (opening-range break with the cost cap), candidate, not a finalist: 1 of 5 passes counted** (pass 1: no
  trade when the first 5-minute bar's body is under 25% of its range). **v5 = v1 beats v0 on validation**: +0.053R vs
  +0.007R a trade, demo +3.41% vs -1.42% a year at 0.25% (v0 hit the 15% drawdown halt). It still fails the paper route
  (11 of 13: PF 1.069 under 1.1; negative without its best instrument and without its best 10 days).
- **Grade B: neither.** Both miss PF 1.3, +0.15R, drawdown 25% at 1% risk and Monte Carlo dd95 35%. At 1% risk every
  version hits the 15% drawdown halt within 16-69 trades on validation.
- Decay from tuning shows in S2: design choose +0.143R, check +0.245R, validation +0.053R.

## Headline: v0 against v5 on VALIDATION, pass by pass (demo 0.25% risk, 1x costs; % a year / max dd / trades a year)
| Strategy | Version | Pass result | Choose (2017-22 odd months) | Check (2017-22 even months) | **Validation 2023-26** | Valid mean R / PF / win vs BE win |
|---|---|---|---|---|---|---|
| S1 | v0 = I1g3 | - | -0.79% / 12.3% / 429 | +23.76% / 6.2% / 395 | **+7.38% / 12.1% / 416** | +0.075 / 1.17 / 39.7% vs 36.0% |
| S1 | v1 | pass 1: no change found | = v0 | = v0 | = v0 | = v0 |
| S1 | v2 | pass 2: no change found | = v0 | = v0 | = v0 | = v0 |
| S1 | v3 | pass 3: no change found | = v0 | = v0 | = v0 | = v0 |
| S1 | v4 | pass 4: no change found | = v0 | = v0 | = v0 | = v0 |
| S1 | v5 | pass 5: no change found | = v0 | = v0 | **= v0** | = v0 |
| S2 | v0 = O1g4 | - | +3.38% / 9.4% / 281 | +10.63% / 14.0% / 285 | **-1.42% / 15.1% (halted) / 378** | +0.007 / 1.01 / 23.3% vs 23.1% |
| S2 | v1 | **pass 1 counted**: body_min 0.25 | +8.03% / 8.8% / 231 | +14.72% / 7.6% / 234 | **+3.41% / 14.6% / 308** | +0.053 / 1.07 / 25.4% vs 24.2% |
| S2 | v2 | pass 2: no change found | = v1 | = v1 | = v1 | = v1 |
| S2 | v3 | pass 3: no change found | = v1 | = v1 | = v1 | = v1 |
| S2 | v4 | pass 4: no change found | = v1 | = v1 | = v1 | = v1 |
| S2 | v5 | pass 5: no change found | = v1 | = v1 | **= v1** | = v1 |

S1 v0's validation numbers were known from W1 before phase 2 (quoted, not used to choose); this run recomputes them
identically (1,639 trades, +0.0753R, demo +32.39% total, 1% risk halted after 69 trades). S2's validation (v0 and v1)
was first read here, once, after `FREEZE.md`.

## How the passes were run (PHASE2.md, as applied; details in `PASSES.md`)
- Reproduction first: `repro.py` gives W1's I1g3 trades exactly (NQ 2,042 / ES 2,069 identical to `ref_I1g3_*.csv`;
  design 2,472 trades, +0.1066R). `orb2.py` gives W1's O1g4 design trades exactly (1,698, +0.1044R, identical entries
  and R to `w1_nq/out/r2/O1g4_design.parquet`).
- Costs (W1 / lit_amd formula): one fill = 0.25 pt + $2.25 / point value: **NQ 0.3625 pt, ES 0.295 pt**; 2x doubles.
- Slices: design sessions before 2023-01-01, choose = odd calendar months, check = even, by New York entry date.
  Passes ran with `end = 2023-01-01`; no new version touched a validation bar before `FREEZE.md`.
- Score: `round3.demo` (100,000 USD, `config/risk.yaml` account limits, one position per instrument), 0.25% risk,
  1x costs; % a year = (end / start)^(1/3) - 1 over each 36-month slice. Pick = highest return among candidates that meet
  the choose half and keep >= 80% of trades; counted only if the same figure moved the same way on check.
- Contamination: every candidate came from the previous version's choose-slice anatomy and was written in `PASSES.md`
  before it ran. The ES half-size candidates are flagged **seen on validation by W1** everywhere; none became a version.
- Caveat written before any run: S1 v0 earns about 0R on choose (-0.79% a year), so its "5% relative" bar is tiny in
  absolute terms (-0.79% to -0.75%). It did not matter: every S1 pick failed on check.
- Score precision fault (fixed after pass 3): the first score rounded through round3.demo's 2-decimal total. Re-deciding
  passes 1-3 with the end-equity score (`recheck_p13.py`) changed no pick and no verdict.
- Version budget: S1 24 candidates + v0, S2 18 candidates + v0 (limit 30 each). `versions.csv` lists every one.

## Every version (choose numbers for every candidate; check numbers for each pass's pick only)
Passes 1-3 were scored with the first (2-decimal) score, passes 4-5 with the end-equity score; the difference is under
0.001% a year and changed no decision (`recheck_p13.py`).

| strategy | pass | version | change (delta on previous) | choose %/yr | choose dd | choose trades/yr | choose mean R (weighted) | meets choose half | check %/yr (pick only) | check dd | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S1 | 1 | previous | - | -0.79 | 12.33 | 429 | -0.003 | - | +23.76 | 6.15 | - |
| S1 | 1 | S1-p1a | `{"w_short": 0.5}` | +2.97 | 8.82 | 429 | +0.029 | yes | +13.74 | 3.71 | pick, check failed |
| S1 | 1 | S1-p1b | `{"gap_lo": 1.0, "gap_w": 0.5}` | +1.78 | 10.49 | 429 | +0.020 | yes | - | - |  |
| S1 | 1 | S1-p1c | `{"be_after": 1.0}` | -1.00 | 13.51 | 470 | -0.005 | no | - | - |  |
| S1 | 1 | S1-p1d | `{"hard_stop": 2.0}` | -0.51 | 12.31 | 431 | -0.001 | yes | - | - |  |
| S1 | 1 | S1-p1e | `{"w_inst": {"ES": 0.5}}` [seen on validation by W1] | +0.91 | 8.87 | 429 | +0.011 | yes | - | - |  |
| S1 | 1 | S1-p1f | `{"w_regime": {"mixed": 0.5}}` | +0.79 | 11.88 | 429 | +0.011 | yes | - | - |  |
| S1 | 2 | previous | - | -0.79 | 12.33 | 429 | -0.003 | - | +23.76 | 6.15 | - |
| S1 | 2 | S1-p2a | `{"target_r": 2.0}` | +2.16 | 11.06 | 520 | +0.019 | yes | - | - |  |
| S1 | 2 | S1-p2b | `{"target_r": 1.5}` | +0.47 | 13.02 | 565 | +0.006 | no | - | - |  |
| S1 | 2 | S1-p2c | `{"target_r": 3.0}` | +3.61 | 11.00 | 476 | +0.034 | yes | +20.70 | 6.05 | pick, check failed |
| S1 | 2 | S1-p2d | `{"gap_lo": 1.0, "gap_w": 0.5}` | +1.78 | 10.49 | 429 | +0.020 | yes | - | - |  |
| S1 | 2 | S1-p2e | `{"w_first": 0.5}` | +0.58 | 10.47 | 429 | +0.008 | yes | - | - |  |
| S1 | 3 | previous | - | -0.79 | 12.33 | 429 | -0.003 | - | +23.76 | 6.15 | - |
| S1 | 3 | S1-p3a | `{"add_at_r": 1.0}` | -4.39 | 15.10 | 429 | -0.025 | no | - | - |  |
| S1 | 3 | S1-p3b | `{"add_at_r": 2.0}` | -4.31 | 15.12 | 429 | -0.036 | no | - | - |  |
| S1 | 3 | S1-p3c | `{"entry_buf": 0.1}` | +1.56 | 10.69 | 369 | +0.022 | yes | +20.55 | 6.29 | pick, check failed |
| S1 | 3 | S1-p3d | `{"skip_first_against_gap": true}` | -0.16 | 11.39 | 421 | +0.003 | yes | - | - |  |
| S1 | 4 | previous | - | -0.79 | 12.33 | 429 | -0.003 | - | +23.76 | 6.15 | - |
| S1 | 4 | S1-p4a | `{"w_tod": true}` | +0.74 | 8.89 | 429 | +0.009 | yes | - | - |  |
| S1 | 4 | S1-p4b | `{"w_tod": true, "vt": true}` | +1.72 | 10.66 | 429 | +0.019 | yes | - | - |  |
| S1 | 4 | S1-p4c | `{"w_pday_with": 0.5}` | +1.44 | 9.23 | 429 | +0.016 | yes | - | - |  |
| S1 | 4 | S1-p4d | `{"target_r": 2.0}` | +2.16 | 11.06 | 520 | +0.019 | yes | +17.82 | 5.16 | pick, check failed |
| S1 | 4 | S1-p4e | `{"gap_lo": 1.0, "gap_w": 0.5}` | +1.78 | 10.49 | 429 | +0.020 | yes | - | - |  |
| S1 | 5 | previous | - | -0.79 | 12.33 | 429 | -0.003 | - | +23.76 | 6.15 | - |
| S1 | 5 | S1-p5a | `{"skip_checks": [150, 180]}` | +1.02 | 12.16 | 392 | +0.015 | yes | - | - |  |
| S1 | 5 | S1-p5b | `{"gap_lo": 1.0, "gap_w": 0.5}` | +1.78 | 10.49 | 429 | +0.020 | yes | +23.06 | 6.03 | pick, check failed |
| S1 | 5 | S1-p5c | `{"w_tod": true, "vt": true}` | +1.72 | 10.66 | 429 | +0.019 | yes | - | - |  |
| S1 | 5 | S1-p5d | `{"w_pday_with": 0.5}` | +1.44 | 9.23 | 429 | +0.016 | yes | - | - |  |
| S2 | 1 | previous | - | +3.38 | 9.39 | 281 | +0.056 | - | +10.63 | 13.95 | - |
| S2 | 1 | S2-p1a | `{"body_min": 0.25}` | +8.03 | 8.76 | 231 | +0.143 | yes | +14.72 | 7.63 | counted |
| S2 | 1 | S2-p1b | `{"w_regime": {"mixed": 0.5}}` | +5.02 | 7.37 | 281 | +0.078 | yes | - | - |  |
| S2 | 1 | S2-p1c | `{"w_inst": {"ES": 0.5}}` [seen on validation by W1] | +4.60 | 6.82 | 281 | +0.071 | yes | - | - |  |
| S2 | 1 | S2-p1d | `{"be_at_r": 2.0}` | +5.06 | 7.88 | 281 | +0.079 | yes | - | - |  |
| S2 | 1 | S2-p1e | `{"vt": true}` | +7.43 | 7.07 | 281 | +0.113 | yes | - | - |  |
| S2 | 2 | previous | - | +8.03 | 8.76 | 231 | +0.143 | - | +14.72 | 7.63 | - |
| S2 | 2 | S2-p2a | `{"vt": true}` | +10.13 | 7.79 | 231 | +0.178 | yes | +12.77 | 8.74 | pick, check failed |
| S2 | 2 | S2-p2b | `{"w_regime": {"mixed": 0.5}}` | +9.36 | 7.86 | 231 | +0.163 | yes | - | - |  |
| S2 | 2 | S2-p2c | `{"w_inst": {"ES": 0.5}}` [seen on validation by W1] | +8.79 | 5.27 | 231 | +0.153 | yes | - | - |  |
| S2 | 2 | S2-p2d | `{"be_at_r": 2.0}` | +8.41 | 7.10 | 231 | +0.149 | no | - | - |  |
| S2 | 3 | previous | - | +8.03 | 8.76 | 231 | +0.143 | - | +14.72 | 7.63 | - |
| S2 | 3 | S2-p3a | `{"w_regime": {"mixed": 0.5}}` | +9.36 | 7.86 | 231 | +0.163 | yes | +10.91 | 6.41 | pick, check failed |
| S2 | 3 | S2-p3b | `{"be_at_r": 1.0}` | +8.44 | 5.65 | 231 | +0.148 | yes (end-equity score; no under the first, rounded score) | - | - |  |
| S2 | 3 | S2-p3c | `{"cap": 0.15}` | +6.55 | 9.35 | 277 | +0.101 | no | - | - |  |
| S2 | 3 | S2-p3d | `{"w_inst": {"ES": 0.5}}` [seen on validation by W1] | +8.79 | 5.27 | 231 | +0.153 | yes | - | - |  |
| S2 | 4 | previous | - | +8.03 | 8.76 | 231 | +0.143 | - | +14.72 | 7.63 | - |
| S2 | 4 | S2-p4a | `{"w_pday_with": 0.5}` | +7.61 | 5.60 | 231 | +0.134 | no | - | - |  |
| S2 | 4 | S2-p4b | `{"be_at_r": 1.0}` | +8.44 | 5.65 | 231 | +0.148 | yes | - | - |  |
| S2 | 4 | S2-p4c | `{"w_inst": {"ES": 0.5}}` [seen on validation by W1] | +8.79 | 5.27 | 231 | +0.153 | yes | +13.11 | 6.97 | pick, check failed |
| S2 | 5 | previous | - | +8.03 | 8.76 | 231 | +0.143 | - | +14.72 | 7.63 | - |
| S2 | 5 | S2-p5a | `{"body_min": 0.35}` | +10.35 | 6.75 | 208 | +0.199 | yes | +13.68 | 7.52 | pick, check failed |
| S2 | 5 | S2-p5b | `{"be_at_r": 1.0}` | +8.44 | 5.65 | 231 | +0.148 | yes | - | - |  |

## What the choose-slice anatomy showed, and why the passes failed (route C reading)
- **S1:** v0's choose half is flat (-0.003R, best 10 days +115.5R, without them -0.094R) while its check half earns
  +0.226R. Every lever that lifted choose cut a segment that lost on choose but earned on check: shorts at half size
  (choose +2.97% a year, check +13.74% vs +23.76%), a 3R target (check +20.70%), an entry buffer (+20.55%), a 2R target
  (+17.82%), the gap weight (+23.06%). Exits barely moved choose (the 30-minute trail ~= holding to 16:00; a 2R
  protective stop -0.79% to -0.51% a year, never the pick; a break-even stop at +1R lost); a scale-in at +1R / +2R lost
  on choose (-4.4% a year).
  Cause in one line: the rule's edge sits in a handful of trend days, so any slice-level rule learned from one half is
  noise on the other. Route C: not another filter; a direction-free payoff or a trend-day forecast known before the
  open, neither of which this data supports (the repo's day-direction work is a coin flip, D-072, D-176).
- **S2:** the body filter (a weak first bar has no opening-drive information; Zarattini & Aziz already skip dojis)
  held on check and on validation. The later picks (vol-target size, mixed-regime half size, ES half size, body 0.35)
  each raised choose and lowered check; BE at 2R missed the choose bar; BE at 1R met it (+8.4359% vs +8.4358% needed) but was
  never the pick, so it has no check read; a looser cost cap and half size with the prior day's direction lowered choose.
  Cause: same as S1, the residual edge is a few days; and ES carries no edge on validation (-0.052R) while NQ does
  (+0.129R). NQ-only would cut about 31% of S2's trades (the 20% trades rule) and was seen on validation by W1.

## The three backtests (design, then the one validation read) — `out/tables.md`
Backtest 1 (simulator): S1 runs `im2.run` = W1 `im_rule.run` (W1 reconciled its F-IM loop with `sim.run`: 132 of 132
trades); S2 runs lit_amd `sim.py` through W1 `common.run` unchanged; `s2_rule.py` (standalone) reproduces it trade for
trade (NQ 1,653 / ES 957, `final_rules.py`). Backtest 2: both instruments, 1x, demo. Backtest 3: 2x costs, both controls
(W1 `controls.py`: random day in the same regime and hour, 20 draws; signal shifted 1-7 days, 5 draws; S1 uses the
same logic with this version's exits), 5,000-draw day-clustered Monte Carlo, without the best instrument / best 10 days.
| version / split | trades / days / a year | win / BE win | mean R 1x / 2x / gross | PF 1x / 2x | control random / shift | w/o best inst / best 10 days | boot mean R 5/50/95 | MC dd95 0.25% / 1% | demo 0.25% 1x %/yr / dd | 0.25% 2x | 1% 1x | 1% 2x |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S1_v0 design | 2472 / 961 / 412.0 | 0.364 / 0.317 | +0.1066 / +0.0498 / +0.1634 | 1.234 / 1.101 | -0.0282 / +0.0077 | +0.1049 / +0.0295 | +0.036 / +0.105 / +0.181 | 22.5 / 66.1 | +10.81 / 9.5 | -2.74 / 15.3 H | -1.99 / 15.4 H | -2.67 / 15.0 H |
| S1_v0 VALID | 1639 / 635 / 415.7 | 0.397 / 0.360 | +0.0753 / +0.0475 / +0.1031 | 1.172 / 1.104 | -0.0170 / -0.0319 | +0.0478 / -0.0324 | -0.008 / +0.074 / +0.161 | 23.2 / 67.1 | +7.38 / 12.1 | +4.32 / 14.6 | -3.14 / 16.5 H | -3.65 / 17.8 H |
| S2_v0 design | 1698 / 1197 / 283.0 | 0.250 / 0.227 | +0.1044 / +0.0596 / +0.1491 | 1.135 / 1.074 | -0.0022 / +0.0012 | -0.0104 / +0.0029 | -0.005 / +0.103 / +0.218 | 30.8 / 79.6 | +6.94 / 14.3 | +0.72 / 15.1 H | -2.78 / 15.6 H | -2.84 / 15.9 H |
| S2_v0 VALID | 1492 / 904 / 378.4 | 0.233 / 0.231 | +0.0071 / -0.0291 / +0.0434 | 1.009 / 0.964 | +0.0117 / -0.0605 | -0.0558 / -0.1058 | -0.107 / +0.004 / +0.123 | 42.8 / 91.0 | -1.42 / 15.1 H | -3.38 / 15.4 H | -4.40 / 16.2 H | -4.54 / 16.8 H |
| S2_v1 design | 1395 / 1016 / 232.5 | 0.277 / 0.233 | +0.1944 / +0.1511 / +0.2377 | 1.262 / 1.195 | +0.0086 / -0.0045 | +0.0559 / +0.0751 | +0.074 / +0.193 / +0.319 | 21.0 / 63.0 | +11.33 / 10.2 | +8.56 / 10.7 | -2.69 / 15.1 H | -2.68 / 15.1 H |
| S2_v1 VALID | 1215 / 781 / 308.2 | 0.254 / 0.242 | +0.0527 / +0.0172 / +0.0882 | 1.069 / 1.022 | +0.0070 / -0.0440 | -0.0523 / -0.0798 | -0.070 / +0.051 / +0.184 | 32.9 / 81.8 | +3.41 / 14.6 | -1.48 / 15.0 H | -4.15 / 15.4 H | -4.30 / 15.9 H |

(H = halted by the 15% drawdown rule; return a year from the demo end equity, design 6.0 years, validation 2023-01-01..last bar)

- S1_v0 design years (n, 1x, 2x): 2017 416 -0.047 -0.167; 2018 396 +0.366 +0.299; 2019 420 -0.041 -0.103; 2020 387 +0.167 +0.132; 2021 397 +0.109 +0.072; 2022 456 +0.104 +0.082
  regimes (n, 1x | 2x): bear 397 +0.099 | +0.075; bull 1220 +0.086 | +0.026; mixed 528 +0.227 | +0.188; none 327 -0.000 | -0.117
  by instrument: ES 1227 +0.1049 PF 1.206; NQ 1245 +0.1083 PF 1.269
- S1_v0 VALID years (n, 1x, 2x): 2023 409 +0.028 -0.008; 2024 418 +0.203 +0.168; 2025 382 +0.009 -0.013; 2026 430 +0.056 +0.036
  regimes (n, 1x | 2x): bear 111 +0.189 | +0.175; bull 1144 +0.074 | +0.043; mixed 384 +0.046 | +0.023
  by instrument: ES 842 +0.0478 PF 1.100; NQ 797 +0.1044 PF 1.262
- S2_v0 design years (n, 1x, 2x): 2017 104 -0.128 -0.199; 2018 254 +0.206 +0.155; 2019 234 +0.122 +0.065; 2020 351 +0.041 +0.001; 2021 339 +0.155 +0.115; 2022 416 +0.102 +0.068
  regimes (n, 1x | 2x): bear 364 +0.142 | +0.108; bull 808 +0.135 | +0.088; mixed 449 +0.097 | +0.053; none 77 -0.353 | -0.427
  by instrument: ES 504 -0.0104 PF 0.987; NQ 1194 +0.1528 PF 1.199
- S2_v0 VALID years (n, 1x, 2x): 2023 342 -0.007 -0.050; 2024 349 +0.028 -0.010; 2025 396 +0.042 +0.006; 2026 405 -0.033 -0.062
  regimes (n, 1x | 2x): bear 123 -0.218 | -0.245; bull 1013 +0.029 | -0.008; mixed 356 +0.022 | -0.014
  by instrument: ES 588 -0.0558 PF 0.933; NQ 904 +0.0481 PF 1.063
- S2_v1 design years (n, 1x, 2x): 2017 91 -0.036 -0.106; 2018 205 +0.377 +0.327; 2019 191 +0.194 +0.139; 2020 291 +0.132 +0.094; 2021 279 +0.205 +0.164; 2022 338 +0.191 +0.159
  regimes (n, 1x | 2x): bear 288 +0.278 | +0.247; bull 674 +0.222 | +0.175; mixed 366 +0.158 | +0.116; none 67 -0.245 | -0.317
  by instrument: ES 446 +0.0559 PF 1.073; NQ 949 +0.2595 PF 1.356
- S2_v1 VALID years (n, 1x, 2x): 2023 282 +0.072 +0.029; 2024 289 +0.043 +0.006; 2025 320 +0.061 +0.025; 2026 324 +0.036 +0.009
  regimes (n, 1x | 2x): bear 91 -0.172 | -0.196; bull 841 +0.071 | +0.034; mixed 283 +0.071 | +0.037
  by instrument: ES 511 -0.0523 PF 0.936; NQ 704 +0.1289 PF 1.177

**S1_v0 paper route (12/13):** d_trades>=30 yes, d_mean>0_and_boot5>0 yes, d_pf>=1.2 yes, d_2x>0 yes, d_beats_random yes, d_beats_shift yes, v_trades>=30 yes, v_mean>0 yes, v_2x>0 yes, v_pf>=1.1 yes, v_wo_best NO, v_beats_random yes, v_3of4_years yes, paper_route_pass NO
**S1_v0 grade-B gates (validation, dd at 1% risk):** trades yes, pf NO, dd NO, exp NO, oos_is yes, pass NO, 2x>0 yes, mc_dd95<=35 NO, all NO; valid max dd at 1% 41.99%, MC dd95 67.068%

**S2_v0 paper route (6/13):** d_trades>=30 yes, d_mean>0_and_boot5>0 NO, d_pf>=1.2 NO, d_2x>0 yes, d_beats_random yes, d_beats_shift yes, v_trades>=30 yes, v_mean>0 yes, v_2x>0 NO, v_pf>=1.1 NO, v_wo_best NO, v_beats_random NO, v_3of4_years NO, paper_route_pass NO
**S2_v0 grade-B gates (validation, dd at 1% risk):** trades yes, pf NO, dd NO, exp NO, oos_is NO, pass NO, 2x>0 NO, mc_dd95<=35 NO, all NO; valid max dd at 1% 56.46%, MC dd95 90.989%

**S2_v1 paper route (11/13):** d_trades>=30 yes, d_mean>0_and_boot5>0 yes, d_pf>=1.2 yes, d_2x>0 yes, d_beats_random yes, d_beats_shift yes, v_trades>=30 yes, v_mean>0 yes, v_2x>0 yes, v_pf>=1.1 NO, v_wo_best NO, v_beats_random yes, v_3of4_years yes, paper_route_pass NO
**S2_v1 grade-B gates (validation, dd at 1% risk):** trades yes, pf NO, dd NO, exp NO, oos_is NO, pass NO, 2x>0 yes, mc_dd95<=35 NO, all NO; valid max dd at 1% 50.03%, MC dd95 81.814%

## Paper route and grade B for the final versions (validation)
- **S1 v5 (= I1g3): paper route 12 of 13**, fails "without its best 10 days" (-0.032R). Grade B gates: 100 trades yes;
  PF 1.3 no (1.17); +0.15R no (+0.075); drawdown <= 25% at 1% risk no (42.0%); OOS/IS >= 0.5 yes (0.71); 2x costs > 0 yes
  (+0.048R); Monte Carlo dd95 <= 35% no (67.1%). **Not grade B.** Win rate 39.7% vs break-even 36.0%; 416 trades a year.
- **S2 v5 (= v1), candidate, not a finalist: paper route 11 of 13**, fails PF >= 1.1 (1.069) and without best
  instrument / best 10 days (-0.052R / -0.080R). Grade B gates: trades yes; PF no; +0.15R no (+0.053); drawdown at 1% no
  (50.0%); OOS/IS no (0.27); 2x > 0 yes (+0.017R); Monte Carlo dd95 no (81.8%). **Not grade B.** Win rate 25.4% vs
  break-even 24.2%; 308 trades a year.
- `grade.py` letters were not computed: it grades engine result files, not trade lists (as W1 said).

## Faults found and data notes
1. Score rounding (above): fixed after pass 3, decisions re-checked, none changed.
2. My S1 controls differ from W1's numbers in their random draws (design random -0.028 / shift +0.008 here vs W1 -0.020 /
   -0.004; validation -0.017 / -0.032 vs -0.021 / -0.037): same logic, different draw order. Both beat-the-control
   verdicts are unchanged.
3. Importing W1's `val.py` (for `without_best`) wrote one bytecode cache file in W1's folder:
   `w1_nq/__pycache__/val.cpython-313.pyc` (2026-12-21T17:59:50Z). Nothing else outside `p2_nq/` was written.
4. sd14 (the vol-target input) uses RTH closes not adjusted for the roll jump (stated in `base.day_table`); it only fed
   candidates that failed.
5. Trades a year use the slice's calendar years (design 6.0), so they read 412 where W1 reported 417 (first-to-last
   span).

## What could not be tested
The 2017-22 design years cannot be re-split for a fresh holdout; validation 2023-26 was also read by LIT AMD and by W1
for other NQ rules. NQ-only (both strategies) was ruled out by the trades rule and was seen on validation by W1.
The paper's 2% volatility target in dollars was tested only as an R-weight (S1-p4b, S1-p5c, S2-p1e, S2-p2a).

## Files
`PASSES.md` (append-only log, candidates before results), `FREEZE.md`, `versions.csv` (every version, choose / check /
design / validation rows), `changes.md`, `state.json`, `cands/*.json`; code: `base.py`, `im2.py`, `s1.py`, `orb2.py`,
`anatomy.py`, `anat_orb.py`, `passrun.py`, `recheck_p13.py`, `evalv.py`, `tables.py`, `selfcheck.py`, `repro.py`,
`truncation.py` (20 of 20 signals unchanged for each final rule); final rules: `im2.run` + `final_S1_params.json` +
`ref_S1_v5_{NQ,ES}.csv` (identical to W1's I1g3 lists), `s2_rule.run` + `final_S2_params.json` + `ref_S2_v5_{NQ,ES}.csv`.
Outputs: `out/` (anatomy tables, pass JSONs, eval JSONs, trade parquets, `tables.md`, `passes_table.md`).
