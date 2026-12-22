# Phase 2, index futures (NQ + ES): the five passes (append-only log)

Every candidate below is written here BEFORE it is run. Results are appended under each pass after the run; nothing
above a results block is edited afterwards. Times are UTC.

## Fixed method (2026-12-21T17:44Z, before any candidate ran)
- v0: S1 = I1g3 (reproduced exactly: NQ 2,042 / ES 2,069 trades identical to `ref_I1g3_*.csv`; design 2,472 trades,
  +0.1066R; `repro.py`). S2 = O1g4, **candidate, not a finalist** (reproduced exactly: design 1,698 trades, +0.1044R,
  identical entries and R to W1 `out/r2/O1g4_design.parquet`).
- Slices: design sessions before 2023-01-01; choose = odd calendar months of the New York entry date, check = even.
  Validation is not simulated for any new version until `FREEZE.md` exists (passes run with `end = 2023-01-01`).
- Score (`base.score`): `round3.demo` at 0.25% risk, 1x costs, on the slice's trades only; return a year =
  (end/start)^(1/3) - 1 (each slice = 36 calendar months = 3.0 years); max drawdown (0.25%) and trades a year beside it.
  A size weight w multiplies the account R (pnl = equity x 0.25% x r x w); mean R is reported unweighted and weighted.
- Pick: among the pass's candidates that meet the choose half of the rule (return a year >= previous + 5% of |previous|
  with drawdown not worse, OR drawdown <= previous - 5 points with return not lower) AND keep trades a year >= 80% of
  the previous version's, the highest return a year. If none meets it, the highest return a year is "the best
  candidate" and the pass is "no change found". The pick (only the pick) is then scored on check: it counts if the same
  figure (return, or drawdown, whichever qualified it on choose) moves the same way on check, and trades a year on check
  are >= 80% of the previous version's check figure.
- Caveat stated before any run: S1 v0 earns about 0R on choose (mean -0.003R), so "5% relative" on a near-zero
  return is a very small absolute bar. The rule is applied as written; the report shows the absolute change beside it.
- Lever code is new (`im2.py` intrabar stops, weights, forced control entries). With all levers off it reproduces W1
  exactly; the intrabar stop scan has its own assert self-check (`selfcheck.py`).

## Pass 1 (written 2026-12-21T17:44Z, before running)

### Anatomy (choose slice only; full tables `out/anat_S1_v0.md`, `out/anat_S2_v0.md`)
S1 v0 (1,288 trades, -0.003R, total -4.0R, win 34.5%): longs +0.129R (618) vs shorts -0.125R (670), shorts negative in
every regime including bear (-0.144); trail exits -502R vs time exits +504R; 516 trades held <= 30 min average -0.70R;
154 trades reached >= +1R MFE and still closed below 0 (-139.6R); the 5% / 1% R tails are -1.73R / -3.18R (exits are
only every 30 minutes, the paper's design); small overnight gap vs the band (gap/sigma < 1.28, 60% of trades) loses
(-70.6R), large gaps win (+66.8R); ES -0.055R (649) vs NQ +0.050R (639); regime mixed -0.164R (224), mixed shorts
-0.374R; best 10 days +115.5R, without them -0.094R; the 10:00 entries -0.078R (360, 28% of trades); the paper's vol
weight (1% / sd14) does not line up (its top quintile -0.135R).
S2 v0 (843 trades, +0.056R, win 23.6%): weak first 5-minute bodies (body / range <= 0.286) -0.305R (170), strong
bodies (> 0.734) +0.355R; regime mixed -0.202R (178), none (2017 warm-up) -0.50R (43); ES -0.099R (244) vs NQ +0.120R
(599); 209 stop-outs had first reached >= +1R, 89 had reached >= +2R; 10R targets hit 16 times; the vol weight
(1% / sd14) lines up: top quintile (calm) +0.253R, bottom (wild) -0.039R; best 10 days +139.8R, without them -0.112R.
The trades rule (no more than 20% fewer trades) rules out long-only S1 (-52%), NQ-only (-50% / -29%), skipping the
10:00 check (-28%), gap filters (-60%): sizes and exits are the levers that keep the trade count.

### S1 candidates (each vs v0, alone)
- S1-p1a `w_short=0.5`: shorts at half size. Hypothesis: shorts lose on choose in every regime (-0.125R); the index
  drift is long; halving them keeps every trade.
- S1-p1b `gap_lo=1.0, gap_w=0.5`: half size when |O/Cp - 1| < 1.0 x sigma at the decision. Hypothesis: with no
  overnight gap the band sits on the open and breaks are noise (gap/sigma < 1.28 lost -70.6R).
- S1-p1c `be_after=1.0`: intrabar stop to entry once the price has gone +1R (1m bars, from the next bar). Hypothesis:
  154 trades reached +1R then closed below 0 (-139.6R).
- S1-p1d `hard_stop=2.0`: intrabar stop at 2R from entry. Hypothesis: the left tail (5% at -1.73R, worst -6.7R) drives
  the drawdown; a 2R stop cuts it with little effect on the median trade.
- S1-p1e `w_inst ES=0.5`: ES at half size. Hypothesis: ES -0.055R vs NQ +0.050R on choose. **Seen on validation by W1**
  (W1's report showed NQ stronger than ES on 2023-26); tested only because the choose anatomy shows it on its own.
- S1-p1f `w_regime mixed=0.5`: half size when the prior-day regime label is mixed. Hypothesis: mixed -0.164R (224),
  mixed shorts -0.374R.

### S2 candidates (each vs v0, alone)
- S2-p1a `body_min=0.25`: no trade when the first 5-minute bar's |close - open| < 0.25 x its high - low. Hypothesis:
  a weak first bar carries no opening-drive information (body <= 0.286: -0.305R); 0.25 is a round number below the
  quintile edge so the cut stays under 20% of trades.
- S2-p1b `w_regime mixed=0.5`: half size in mixed regime. Hypothesis: mixed -0.202R on both sides.
- S2-p1c `w_inst ES=0.5`: ES at half size. Hypothesis: ES -0.099R vs NQ +0.120R on choose. **Seen on validation by W1**
  (instrument selection; for O1g4 W1 also showed it on design).
- S2-p1d `be_at_r=2.0`: stop to entry once a 1m close is +2R (sim.py `manage`). Hypothesis: 89 stop-outs had first
  reached +2R.
- S2-p1e `vt=True`: size weight w = clip(median of sd14 over the prior 250 sessions / sd14, 0.5, 2) (sd14 = 14-session
  std of daily close returns up to the prior close; both known before the open). Hypothesis: calm days (high 1%/sd14
  weight) +0.253R vs wild days -0.039R; this is the Zarattini papers' own volatility sizing, centred on 1 by the
  instrument's own trailing median.

### S1 pass 1 result (2026-12-21T17:46Z, appended after the run)
- previous v0: choose -0.79%/yr, dd 12.33%, 429/yr, -0.003R(w); check +23.76%/yr, dd 6.15%, 395/yr, +0.226R(w)
- S1-p1a: choose +2.97%/yr, dd 8.82%, 429/yr, +0.029R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True}
- S1-p1b: choose +1.78%/yr, dd 10.49%, 429/yr, +0.020R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True}
- S1-p1c: choose -1.00%/yr, dd 13.51%, 470/yr, -0.005R(w); meets choose half: no {'ret_up': False, 'dd_down': False, 'trades_ok': True}
- S1-p1d: choose -0.51%/yr, dd 12.31%, 431/yr, -0.001R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True}
- S1-p1e: choose +0.91%/yr, dd 8.87%, 429/yr, +0.011R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True} [seen on validation by W1]
- S1-p1f: choose +0.79%/yr, dd 11.88%, 429/yr, +0.011R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True}
- pick S1-p1a: check +13.74%/yr, dd 3.71%, 395/yr, +0.137R(w) (figure ret_up); **pass 1: no change found, v1 = v0**

### S2 pass 1 result (2026-12-21T17:46Z, appended after the run)
- previous v0: choose +3.38%/yr, dd 9.39%, 281/yr, +0.056R(w); check +10.63%/yr, dd 13.95%, 285/yr, +0.152R(w)
- S2-p1a: choose +8.03%/yr, dd 8.76%, 231/yr, +0.143R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True}
- S2-p1b: choose +5.02%/yr, dd 7.37%, 281/yr, +0.078R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True}
- S2-p1c: choose +4.60%/yr, dd 6.82%, 281/yr, +0.071R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True} [seen on validation by W1]
- S2-p1d: choose +5.06%/yr, dd 7.88%, 281/yr, +0.079R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True}
- S2-p1e: choose +7.43%/yr, dd 7.07%, 281/yr, +0.113R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True}
- pick S2-p1a: check +14.72%/yr, dd 7.63%, 234/yr, +0.245R(w) (figure ret_up); **counted -> v1 = S2-p1a**

## Pass 2 (written 2026-12-21T17:51Z, before running)

### Anatomy
S1 v1 = v0 (pass 1 found no change), so the anatomy is v0's choose slice, read further (all choose only):
- Trail exits are about as good as holding to 16:00 (-0.540R vs -0.563R), so a looser trail is not the lever.
- Give-back: of the trades whose MFE reached +2R (248), the realised sum is +425.9R; a 2R exit on all of them would have
  been about +496R gross. At +1.5R: 345 trades, +459.5R realised vs 517.5R; at +3R: 141 trades, +374.8R vs 423R. The
  30-minute exit lets the paper's trades hand back most of a 2R excursion; an intrabar limit target keeps it.
- A protective stop does not help (trades with MAE > 1.25R lost -289R; a stop there would have booked -290R).
- The 10:00 entries: -0.078R (360), against-gap 10:00 entries -0.369R (65); later entries +0.03R.
- Pass 1 runner-up on choose: the gap weight (S1-p1b, +1.78%/yr, dd 10.49%) was eligible but not checked.
S2 v1 (692 trades, +0.143R, choose): mixed regime -0.185R (149); ES -0.062R (216) vs NQ +0.237R (476); calm days
(vol weight top two quintiles) +0.251R / +0.351R vs middle -0.009 / -0.064; 149 stop-outs first reached +1R, 56
reached +2R; a lower target does not help (5R would cap the 77 trades past 5R that average +5.19R; 3R loses about
60R); pass 1 runner-ups on choose (vs v0): vt +7.43%/yr, BE 2R +5.06, mixed half +5.02, ES half +4.60.

### S1 candidates (each vs v1 = v0, alone)
- S1-p2a `target_r=2.0`: intrabar limit target at +2R (fill at the target only on a trade-through by one tick; stop first
  when both in one bar); flat after it, the next 30-minute check may re-enter. Hypothesis: the give-back above.
- S1-p2b `target_r=1.5`: same at +1.5R.
- S1-p2c `target_r=3.0`: same at +3R.
- S1-p2d `gap_lo=1.0, gap_w=0.5`: pass 1's unchecked runner-up (its choose numbers are already known: +1.78%/yr).
- S1-p2e `w_first=0.5`: half size on entries at the first check (10:00). Hypothesis: the opening 30 minutes are noisier
  than the 14-day band says (10:00 entries -0.078R).

### S2 candidates (each vs v1, alone)
- S2-p2a `vt=true` (pass 1 runner-up; the calm-day pattern holds in v1's anatomy).
- S2-p2b `w_regime mixed=0.5` (mixed -0.185R in v1).
- S2-p2c `w_inst ES=0.5` (ES -0.062R in v1). **Seen on validation by W1.**
- S2-p2d `be_at_r=2.0` (56 stop-outs had reached +2R in v1).

### S1 pass 2 result (2026-12-21T17:51Z, appended after the run)
- previous v1: choose -0.79%/yr, dd 12.33%, 429/yr, -0.003R(w); check +23.76%/yr, dd 6.15%, 395/yr, +0.226R(w)
- S1-p2a: choose +2.16%/yr, dd 11.06%, 520/yr, +0.019R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True}
- S1-p2b: choose +0.47%/yr, dd 13.02%, 565/yr, +0.006R(w); meets choose half: no {'ret_up': False, 'dd_down': False, 'trades_ok': True}
- S1-p2c: choose +3.61%/yr, dd 11.00%, 476/yr, +0.034R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True}
- S1-p2d: choose +1.78%/yr, dd 10.49%, 429/yr, +0.020R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True}
- S1-p2e: choose +0.58%/yr, dd 10.47%, 429/yr, +0.008R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True}
- pick S1-p2c: check +20.70%/yr, dd 6.05%, 446/yr, +0.172R(w) (figure ret_up); **pass 2: no change found, v2 = v1**

### S2 pass 2 result (2026-12-21T17:51Z, appended after the run)
- previous v1: choose +8.03%/yr, dd 8.76%, 231/yr, +0.143R(w); check +14.72%/yr, dd 7.63%, 234/yr, +0.245R(w)
- S2-p2a: choose +10.13%/yr, dd 7.79%, 231/yr, +0.178R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True}
- S2-p2b: choose +9.36%/yr, dd 7.86%, 231/yr, +0.163R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True}
- S2-p2c: choose +8.79%/yr, dd 5.27%, 231/yr, +0.153R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True} [seen on validation by W1]
- S2-p2d: choose +8.41%/yr, dd 7.10%, 231/yr, +0.149R(w); meets choose half: no {'ret_up': False, 'dd_down': False, 'trades_ok': True}
- pick S2-p2a: check +12.77%/yr, dd 8.74%, 234/yr, +0.214R(w) (figure ret_up); **pass 2: no change found, v2 = v1**

## Pass 3 (written 2026-12-21T17:53Z, before running)
Rule note (already how passrun.py worked in passes 1-2, now written out): a candidate that meets both halves on choose
(return up 5% AND drawdown down 5 points) is judged on check by the RETURN, the stricter figure, so a pure de-risking
cannot pass on drawdown alone while its return falls.

### Anatomy
S1 v2 = v0 (choose, as in passes 1-2). Pass 1-2 picks failed on check: halving the losing choose segments (shorts) and
capping trend days (3R target) both cost return on check. What the choose anatomy still offers that is neither:
- Profits come from the 356 trades held to 16:00 (+504R; MFE >= 3R trades +374.8R). Adding size once a trade has proven
  itself (in profit at a 30-minute close) puts more on those days without cutting any trade. Untested hypothesis.
- Entries that only just clear the band lose: overshoot beyond the band < 0.092R -0.070R (20% of trades), < 0.215R
  -0.058R; > 0.857R +0.100R.
- The 10:00 entries against the overnight gap: 65 trades, -0.369R (-24.0R), 5% of trades.
S2 v2 = v1 (choose): from pass 2's table, unchecked eligible runner-ups: mixed half (+9.36%/yr, dd 7.86), ES half
(+8.79, dd 5.27). From v1's anatomy: 149 stop-outs had first reached +1R (BE at 2R just missed the 5% bar: +8.41 vs
+8.43 needed); cost share bins up to the 10% cap are all positive (+0.04 to +0.40R), so the cap may be too tight.

### S1 candidates (each vs v2 = v0, alone)
- S1-p3a `add_at_r=1.0`: at a 30-minute check, if the position is >= +1R in profit at the decision close (and the exit
  rule did not fire), add one unit at the next open (same 1R), once; both exit together. Hypothesis: trend days carry the
  rule; this sizes into them. Note: the position risk can reach 2 x 0.25%; R stays in the first unit's 1R.
- S1-p3b `add_at_r=2.0`: same at +2R.
- S1-p3c `entry_buf=0.1`: a new entry needs the decision close beyond the band by 0.1 x 1R. Hypothesis: barely-through
  entries are noise (overshoot < 0.092R: -0.070R).
- S1-p3d `skip_first_against_gap=true`: no 10:00 entry against the gap direction (65 trades, -0.369R).

### S2 candidates (each vs v2 = v1, alone)
- S2-p3a `w_regime mixed=0.5` (pass 2's unchecked runner-up).
- S2-p3b `be_at_r=1.0` (149 stop-outs first reached +1R).
- S2-p3c `cap=0.15`: looser cost cap (the cost bins inside the cap are all positive). Adds trades.
- S2-p3d `w_inst ES=0.5` (pass 2's unchecked runner-up). **Seen on validation by W1.**

### S1 pass 3 result (2026-12-21T17:53Z, appended after the run)
- previous v2: choose -0.79%/yr, dd 12.33%, 429/yr, -0.003R(w); check +23.76%/yr, dd 6.15%, 395/yr, +0.226R(w)
- S1-p3a: choose -4.39%/yr, dd 15.10%, 429/yr, -0.025R(w); meets choose half: no {'ret_up': False, 'dd_down': False, 'trades_ok': True}
- S1-p3b: choose -4.31%/yr, dd 15.12%, 429/yr, -0.036R(w); meets choose half: no {'ret_up': False, 'dd_down': False, 'trades_ok': True}
- S1-p3c: choose +1.56%/yr, dd 10.69%, 369/yr, +0.022R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True}
- S1-p3d: choose -0.16%/yr, dd 11.39%, 421/yr, +0.003R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True}
- pick S1-p3c: check +20.55%/yr, dd 6.29%, 341/yr, +0.229R(w) (figure ret_up); **pass 3: no change found, v3 = v2**

### S2 pass 3 result (2026-12-21T17:53Z, appended after the run)
- previous v2: choose +8.03%/yr, dd 8.76%, 231/yr, +0.143R(w); check +14.72%/yr, dd 7.63%, 234/yr, +0.245R(w)
- S2-p3a: choose +9.36%/yr, dd 7.86%, 231/yr, +0.163R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True}
- S2-p3b: choose +8.44%/yr, dd 5.65%, 231/yr, +0.148R(w); meets choose half: no {'ret_up': False, 'dd_down': False, 'trades_ok': True}
- S2-p3c: choose +6.55%/yr, dd 9.35%, 277/yr, +0.101R(w); meets choose half: no {'ret_up': False, 'dd_down': False, 'trades_ok': True}
- S2-p3d: choose +8.79%/yr, dd 5.27%, 231/yr, +0.153R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True} [seen on validation by W1]
- pick S2-p3a: check +10.91%/yr, dd 6.41%, 234/yr, +0.184R(w) (figure ret_up); **pass 3: no change found, v3 = v2**

### Correction note after pass 3 (appended 2026-12-21T17:56Z)
`base.score` rounded the return through round3.demo's 2-decimal `total_pct`; S2-p3b sat on the 5% line (8.4359 vs
8.4358 needed when computed from the demo's end equity, 8.435 vs 8.4357 with the rounding). The score now uses the end
equity (4 decimals). `recheck_p13.py` re-decided passes 1-3 with it: every pick and every verdict is unchanged; the only
difference is that S2-p3b is also eligible on choose (it was not the pick: S2-p3a returned more).

## Pass 4 (written 2026-12-21T17:56Z, before running)

### Anatomy (choose only)
S1 v3 = v0. New reads of the choose slice:
- Trades against the prior session's direction +0.079R (634) vs with it -0.077R (647) (prior session = RTH
  close-to-close, known before the open).
- By entry time: 10:00-11:30 +0.021R (735, median band 0.26%), 12:00-13:30 -0.147R (279, 0.40%), 14:00-15:00 +0.080R
  (274, 0.52%). Under R sizing the position is 1 / band, so the 10:00 entries carry about twice the notional of the
  afternoon ones; the paper (Zarattini et al.) sizes by notional (AUM / open x min(4, 2% / daily vol)), the same for
  every check.
- Overnight range vs ADR: no pattern (-0.04 to +0.04R).
S2 v3 = v1 (choose): trades against the prior session's direction +0.239R (365) vs with it +0.040R (326); gap
direction: against +0.177R, with +0.119R; of the 338 trades whose MFE reached +1R, 149 were stopped at -1R.
Unchecked eligible runner-ups on choose: S1 target 2R (+2.16%/yr), gap weight (+1.78); S2 BE at 1R (+8.436, dd 5.65),
ES half (+8.79, dd 5.27, seen on validation by W1).

### S1 candidates (each vs v3 = v0, alone)
- S1-p4a `w_tod=true`: the paper's notional sizing, time-of-day part: weight = the band at the decision / the day's mean
  band over the entry checks (pre-open facts; the day's mean weight is 1). Hypothesis: 10:00 entries carry the most
  notional under R sizing and lose.
- S1-p4b `w_tod=true, vt=true`: the paper's full sizing (time-of-day part x the daily vol target, vt as in base.py).
  The paper's own rule; the vt half is not supported by S1's choose anatomy (stated before the run).
- S1-p4c `w_pday_with=0.5`: half size when the trade's side matches the prior session's return sign.
- S1-p4d `target_r=2.0` (pass 2's unchecked runner-up).
- S1-p4e `gap_lo=1.0, gap_w=0.5` (pass 1-2's unchecked runner-up).

### S2 candidates (each vs v3 = v1, alone)
- S2-p4a `w_pday_with=0.5`: half size when the trade's side matches the prior session's return sign (+0.040R vs
  +0.239R).
- S2-p4b `be_at_r=1.0` (pass 3's unchecked runner-up).
- S2-p4c `w_inst ES=0.5` (unchecked runner-up). **Seen on validation by W1.**

### S1 pass 4 result (2026-12-21T17:57Z, appended after the run)
- previous v3: choose -0.79%/yr, dd 12.33%, 429/yr, -0.003R(w); check +23.76%/yr, dd 6.15%, 395/yr, +0.226R(w)
- S1-p4a: choose +0.74%/yr, dd 8.89%, 429/yr, +0.009R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True}
- S1-p4b: choose +1.72%/yr, dd 10.66%, 429/yr, +0.019R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True}
- S1-p4c: choose +1.44%/yr, dd 9.23%, 429/yr, +0.016R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True}
- S1-p4d: choose +2.16%/yr, dd 11.06%, 520/yr, +0.019R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True}
- S1-p4e: choose +1.78%/yr, dd 10.49%, 429/yr, +0.020R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True}
- pick S1-p4d: check +17.82%/yr, dd 5.16%, 489/yr, +0.136R(w) (figure ret_up); **pass 4: no change found, v4 = v3**

### S2 pass 4 result (2026-12-21T17:57Z, appended after the run)
- previous v3: choose +8.03%/yr, dd 8.76%, 231/yr, +0.143R(w); check +14.72%/yr, dd 7.63%, 234/yr, +0.245R(w)
- S2-p4a: choose +7.61%/yr, dd 5.60%, 231/yr, +0.134R(w); meets choose half: no {'ret_up': False, 'dd_down': False, 'trades_ok': True}
- S2-p4b: choose +8.44%/yr, dd 5.65%, 231/yr, +0.148R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True}
- S2-p4c: choose +8.79%/yr, dd 5.27%, 231/yr, +0.153R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True} [seen on validation by W1]
- pick S2-p4c: check +13.11%/yr, dd 6.97%, 234/yr, +0.217R(w) (figure ret_up); **pass 4: no change found, v4 = v3**

## Pass 5 (written 2026-12-21T17:58Z, before running)
Candidates whose check run already failed against this same previous version are not re-listed: v4 = v0 (S1) and
v4 = v1 (S2), so a re-run would repeat the same, already-recorded check result. Unchecked eligible runner-ups may be
re-listed (their choose numbers are known and stated).

### Anatomy (choose only)
S1 v4 = v0: entries at the 12:00 and 12:30 checks: 201 trades (15.6%), -0.182R, vs the rest +0.030R (the midday lull:
the 12:00-13:30 block was -0.147R in pass 4's read). Unchecked eligible runner-ups: gap weight (+1.78%/yr, dd 10.49),
the paper's full sizing (+1.72, dd 10.66), prior-day half (+1.44, dd 9.23), ES half (+0.91, dd 8.87, seen on validation
by W1), mixed half (+0.79), time-of-day sizing (+0.74), 10:00 half (+0.58), 10:00 against-gap skip (-0.16).
S2 v4 = v1: first-bar body < 0.35 of its range: 68 trades (9.8%), -0.369R; < 0.40: 111, -0.132R; < 0.45: 173, +0.041R.
Unchecked eligible runner-up: BE at 1R (+8.436%/yr, dd 5.65).

### S1 candidates (each vs v4 = v0, alone)
- S1-p5a `skip_checks=[150, 180]`: no new entry at the 12:00 and 12:30 checks (exits still run). Hypothesis: midday
  breaks come on the lunch lull's thin volume and fail.
- S1-p5b `gap_lo=1.0, gap_w=0.5` (runner-up).
- S1-p5c `w_tod=true, vt=true` (runner-up; the paper's own sizing).
- S1-p5d `w_pday_with=0.5` (runner-up).

### S2 candidates (each vs v4 = v1, alone)
- S2-p5a `body_min=0.35`: a stronger opening-drive bar (the pass 1 lever, extended; < 0.35 lost -0.369R).
- S2-p5b `be_at_r=1.0` (runner-up).

### S1 pass 5 result (2026-12-21T17:58Z, appended after the run)
- previous v4: choose -0.79%/yr, dd 12.33%, 429/yr, -0.003R(w); check +23.76%/yr, dd 6.15%, 395/yr, +0.226R(w)
- S1-p5a: choose +1.02%/yr, dd 12.16%, 392/yr, +0.015R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True}
- S1-p5b: choose +1.78%/yr, dd 10.49%, 429/yr, +0.020R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True}
- S1-p5c: choose +1.72%/yr, dd 10.66%, 429/yr, +0.019R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True}
- S1-p5d: choose +1.44%/yr, dd 9.23%, 429/yr, +0.016R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True}
- pick S1-p5b: check +23.06%/yr, dd 6.03%, 395/yr, +0.218R(w) (figure ret_up); **pass 5: no change found, v5 = v4**

### S2 pass 5 result (2026-12-21T17:58Z, appended after the run)
- previous v4: choose +8.03%/yr, dd 8.76%, 231/yr, +0.143R(w); check +14.72%/yr, dd 7.63%, 234/yr, +0.245R(w)
- S2-p5a: choose +10.35%/yr, dd 6.75%, 208/yr, +0.199R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True}
- S2-p5b: choose +8.44%/yr, dd 5.65%, 231/yr, +0.148R(w); meets choose half: yes {'ret_up': True, 'dd_down': False, 'trades_ok': True}
- pick S2-p5a: check +13.68%/yr, dd 7.52%, 208/yr, +0.257R(w) (figure ret_up); **pass 5: no change found, v5 = v4**

## After pass 5 (appended 2026-12-21T18:08Z)
- Passes counted: S1 0 of 5 (v5 = v0 = I1g3); S2 1 of 5 (pass 1, `body_min=0.25`; v5 = v1). Candidates run: S1 24,
  S2 18 (limit 30 each).
- `FREEZE.md` written 2026-12-21T17:59Z (JSON block sha256 15feb3bd...7368), before the one validation run
  (`out/VALID_READ_DONE` = 2026-12-21T18:01:51Z). One prose line of FREEZE.md was corrected before the validation run
  (the JSON block and its hash did not change).
- The design battery (`evalv.py design`) was run twice: after the freeze and before the validation read, then again after
  it only to add the 2x per-year columns; same seeds, identical numbers.
