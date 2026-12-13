# W5 changes (non-crypto existing strategies), round 15, 2026-12-13

Nothing here is wired. Every change lists the exact lines, the measured effect, and whether the evidence is in-sample.
"Unchanged" numbers are fresh engine runs on today's code (post D-186 detector fixes). 24 of 40 versions used
(list in section E; the harness refused a `report.md`, so the report sections E-H live here). Verdict words follow `PREREG.md`: ADOPTED = beats the unchanged rule on validation at 1x and 2x by
the pre-registered tests; PROFITABLE = also p5 > 0 and beats both controls. Nothing below is PROFITABLE.

## A. Code faults found (not YAML; the lead's call)

### A1. The IDX bot's near-miss route walks around every regime gate (real, replayed on live-day data)
`forwardtest/bot.py` `candidates()` (lines ~346-354) offers each scan row that has NOT fired, one per stock, when
`near_miss: true` (config/screener.yaml, wired 2026-12-13). A row exists when >= 70% of the conditions hold
(`scan.MIN_SHARE`), so a rule that fails only because `regime("idx") > 0` is false still makes a row, and the bot buys it
at market at the low size. Replay of the live path on W1's panel for 2026-12-11 (IHSG label bear, 833 stocks that
traded in 20 sessions, `scan.evaluate` = the scan's own row builder, `bot.candidates` = the bot's own function with the
IDX config `{min_rr: 0, near_miss: true}`): 22 rows, 0 fired, **15 stocks offered as near-misses, every one missing
the regime gate** (v10 12, Alt v4 2, Calm v5 1); with `near_miss: false` the bot is offered 0. Recovery Leaders, whose
YAML says "it cannot fire while IHSG is labelled bear", gives 2 more near-miss rows missing only `regime("idx") >= 0`.
So the 7 gates work in the scan (0 fired) but the bot still buys into the bear through near-misses.
Suggested fix, `bot.py` `candidates()`, one clause (the crypto event rules got the same treatment in `scan.EVENT_RULES`):
```python
if not r.get("fired") and not any(str(m).startswith("regime(") for m in r.get("missing") or []) \
        and (name := asset(r["symbol"])) not in taken:
```
Evidence: `out/live_path.json`, `out/live_path_idx-recovery-leaders.json`, `live_path_check.py`. Not a backtest result: a
replay of the real functions on real bars; the 15 are what the next check would be offered, not trades.

### A2. First session after a closure of more than 5 days reads regime NaN, so a gated intraday rule cannot fire
`data/regime.py` `STALE_DAYS = 5`. IHSG sessions with a previous session more than 5 days earlier: 36 since 2000, 10
since 2020 (2024-04-16 after 11 days, 2025-01-30 after 6, 2025-04-08 after 12, 2026-03-25 after 8; the longest gap is 12
days, 2018-06-20). The label is NaN there and `NaN > 0` is false. Small (about 2 sessions a year, hourly rules only; daily bars
use their own session's label). If wanted: `STALE_DAYS` 12 for "idx", or test the age of the index table instead of the calendar gap (lead's call).

### A3. Rounds 13, 14 and 14.5 scored the hourly rules on pre-fix detectors
`idx_round13/w1_replay/trades_replay.pkl` and `trades_design.pkl` were written 2026-12-11 15:22; the D-186 detector fixes
(`prior_period`, `anchored_vwap`) are from 16:03. Fresh runs on today's code (universe A, W1's drops, 1x):
K window (never tuned) gap-down-reversal 105 trades -0.359R -> 129 trades -0.217R; prior-day-high-break 121 -0.282R ->
145 -0.165R; sweep-reclaim 188 -0.143R -> 235 -0.155R; vwap-reclaim 400 -0.198R -> 441 -0.224R. App window (tuned)
gap-down-reversal 56 +0.074R -> 105 -0.112R; prior-day-high-break 86 -0.248R -> 107 +0.081R. The other four rules are
identical trade for trade (|dR| 2e-16). Every W1 round-14 hourly cell and 14.5 `H-OFF` / `H-Q` number for those four
rules is stale; the sign of the conclusion (they lose on K) does not change.

### A4. Round 14 / 14.5 harness no longer runs on today's `data/regime.py`
`round14/w1_idx_bear/common.py prime_regime()` writes labels into `regime._MEMO`; the file now keeps closes there and its
probe raises `AssertionError([-1.0, 0.0])`. The results stand (my 5 bn rerun reproduces 14.5's G2 trade list: 8,305
trades); the scripts need `rg._MEMO["idx"] = (closes, expiry)` as in `common.pin_idx_regime`.

## B. IDX hourly v3 rules (8): a regime gate does not rescue them

Method: gate chosen mechanically on K (Kaggle 2020-04..2023-01, rules never tuned there): allowed labels = those with
>= 15 K trades and mean R > 0 at 1x AND 2x; one validation read on A (app 2024-12..2026-11, the window the rules were
tuned on, so A's level is optimistic and only gated-minus-unchanged is informative).

| rule | K cells that qualify | gate | verdict |
|---|---|---|---|
| ABCD Reversal, Gap-Down Reversal, Opening Range Break, RSI-2 Snapback, Squeeze Release | none | OFF | no regime works on K |
| Prior-Day High Break | mixed (17 trades, 6 days) | `regime("idx") == 0` | A: 11 trades, -0.582R: NOT adopted |
| VWAP Reclaim | mixed (40 trades, 8 days) | `regime("idx") == 0` | A: 60 trades -0.141R vs unchanged +0.087R: NOT adopted |
| Sweep Reclaim | mixed (16 trades, 3 days, 15 in Nov 2020) | `regime("idx") == 0` | A: 33 trades +0.517R vs +0.156R: ADOPTED, not profitable |

### B1. Sweep Reclaim, optional (the only hourly change that survives its own tests)
File `strategies/idx-intraday-sweep-reclaim-v3.yaml`, append to `long.rules`:
```yaml
    - regime("idx") == 0                    # round 15 W5: IHSG mixed label only (chosen on 2020-23 hourly bars)
```
Measured (1x, trades / win (break-even) / mean R [2x] / PF / mean net % / day-clustered p5 of mean R):
- Unchanged, K: 235 / 28% (35%) / -0.155 [-0.383] / 0.73 / -0.59 / -0.373; A: 221 / 33% (26%) / +0.156 [-0.069] / 1.36 / +0.88 / -0.025.
- Gated, K (selection window, in-sample): 16 trades on 3 independent days / 94% / +1.529 [+1.253]. A (one read): 33 trades on
  13 days / 36% (21%) / +0.517 [+0.284] / 2.17 / +3.01% / **p5 -0.179** (so not profitable); without its best 5% of
  stocks +0.149; 16.7 trades a year (unchanged 112).
- Monte Carlo (5,000 day draws), A: mean R 5/50/95 = -0.178 / +0.466 / +1.234; max drawdown at 1% risk -10.9 / -5.5 / -2.7%;
  P(-5R before +5R) 0.20.
- Controls, A: random bars of the same stocks in the mixed label: -0.111 (real beats 100% of 40 seeds); the same
  timestamp on another stock: -0.128 (beats 97.5%). K: random mixed-label bars earn +1.238 (real +1.529 beats 90%): there the
  label alone carries it (one rally, Nov 2020).
- Demo account (Rp 100 m, 1% risk), sweep-reclaim alone: A 1x +9.0% / DD -4.3% against unchanged +11.3% / DD -14.8%; A 2x
  +5.4% / DD -6.2% against -15.4% / DD -23.8%; K 1x +7.0% against -17.6% (6 trades taken).
- In-sample: the gate was chosen on K; its validation window A overlaps the rule's tuning window. Two rebounds out of
  bear labels (Nov 2020, May-Jul 2025) are the whole evidence.

### B2. The other seven: no YAML recommended
- ABCD, Gap-Down, ORB, RSI-2, Squeeze Release: the honest call from K is OFF in every label (bull -0.15 to -0.42R in all
  eight rules; bear negative at 2x everywhere). If Rassam ever wants them off, the line is `status: retired` (D-187 kept them scanning).
  One cell worth knowing: ORB in bear is positive on both windows at 1x (K 40 trades +0.051R, A 30 trades +0.815R) but
  -0.215R at 2x on K, so it fails the 2x rule; gate if wanted: `- regime("idx") < 0`. Not recommended.
- Prior-Day High Break and VWAP Reclaim "mixed": rejected by A (see table).
- Book (8 rules, Rp 100 m, 1% risk, one stock held once): unchanged K 1x -28.8% (DD -35.2%), 2x -52.9%; A 1x +12.2% (DD
  -13.2%), 2x -33.3%. Gated book (5 OFF, 3 on in mixed): K +11.8% / +8.5% (in-sample), A -2.7% (DD -5.9%) / -7.6%. So the
  gated book gives up 15 points at 1x on the tuned window and saves 26 points at 2x; it does not beat the unchanged book
  on A at 1x, so the account rule does not adopt it. Neither book is profitable out of the tuned window.
- Already in every rule: seven need `breadth(50) > 0.5`, gap-down `> 0.4`, which is why the live scan fires nothing in a
  bear market.

## C. IDX dailies (7 gated + Recovery Leaders)

### C1. Gate check
All seven carry `regime("idx") > 0` as a hard rule in `long.rules` (parsed with `load_spec`, not a confluence);
Recovery Leaders carries `regime("idx") >= 0` and `lowest(regime("idx"), 40) < 0`. Replay on 2026-12-11 (label -1): 0
fired rows in 833 stocks. The gate is applied correctly in the scan; the bypass is A1. Recovery Leaders: no change to the YAML.

### C2. Liquidity floor on the book: no change (one lever, 4 versions)
Lever: `sma(close * volume, 20) >= F` in the long rules. Why: W1, 14.5 and this run test the book at Rp 5 bn a session;
the live scan now covers every stock that traded in 20 sessions (833 on 2026-12-11) and no YAML carries a floor. Only 156
of the 833 pass Rp 5 bn, 310 pass 1 bn, 617 pass 0.1 bn. Demo account, 7 rules as wired, Rp 100 m, 1% risk, `batch.demo_account`
(50 orders, median), design = signals before 2018:

| floor | design rule trades | design return 1x / 2x | design DD 1x / 2x | validation return 1x / 2x | validation DD 1x / 2x |
|---|---|---|---|---|---|
| 0.1 bn (L0, coverage check) | 2,110 | +355.2 / +60.0 | -15.7 / -24.3 | +274.9 / +152.6 | -20.7 / -20.6 |
| 1 bn (L1) | 1,445 | +265.4 / +73.5 | -17.2 / -24.5 | not read | |
| 2 bn (L2, best candidate on design 2x) | 1,234 | +270.9 / +135.1 | -17.0 / -20.8 | +278.1 / +183.7 | -25.2 / -22.2 |
| **5 bn (the tested book)** | 964 | **+338.5 / +204.7** | -10.6 / -13.9 | +190.3 / +146.4 | -18.4 / -22.8 |
| 10 bn (L3) | 720 | +132.1 / +71.1 | -13.1 / -23.4 | not read | |

Design picks the 5 bn book over every candidate (2x +204.7 against +135.1 at best), so no floor change is adopted. The
validation read of the best candidate (L2) earns more at 1x (+278% vs +190%) with a deeper drawdown (-25.2% vs -18.4%,
over the 1.25x limit) and the same mean R (0.343 vs 0.344): not adopted. The trades the live scan adds below Rp 5 bn (in
the 0.1 bn run, not in the 5 bn run): design 2,036 trades +0.442R [+0.048R at 2x], validation 2,818 trades +0.570R
[+0.329R]; they are not losers on paper, but their fills are the least believable (one tick of slippage in a name that
trades under Rp 5 bn a day). Option, not an improvement of return: to make the scan match what was tested, add to each of
the seven YAMLs:
```yaml
    - sma(close * volume, 20) >= 5000000000   # the tested universe (round 14 / 14.5 / 15 books)
```
and apply A1's clause to it too, or the near-miss route buys the thin names anyway (`missing` would then hold this rule).
My accounts use the official median of 50 same-day orders, so the unchanged book reads +190.3% / +146.4% (1x / 2x) against
14.5's symbol-order +263.8% / +230.7%; same trades (8,305), different order rule.

## D. NASDAQ rules (3): the SPY regime gate has nothing to switch off; one exit lever is mostly drift

SPY label (round 14 definition) on 101 Nasdaq-100 stocks, bars 2009-01..2026-11 (current constituents: survivorship
caveat applies to every number below). No `regime("us")` exists in the DSL; wiring any US gate needs one.
- Gap Drift: bear cell n=15 on design, -0.336R, so the mechanical gate excludes bear (`bull+mixed`). Validation: bear 22
  trades +0.493R; gated 209 trades +0.545R against +0.540R unchanged: no effect, not adopted.
- Oversold Reversal: no label has a negative design cell (bear 49 trades +0.397R; validation bear 111 trades +0.144R,
  p5 -0.001): no gate. Harmonic PRZ: no label with >= 10 negative design trades: no gate (bear n=5 / 15).

### D1. Gap Drift exit: `time_stop_bars` 20 -> 40 (E2) or -> 90 (E4, the design pick of the D7 refinement)
File `strategies/nasdaq-gap-drift.yaml`:
```yaml
exit:
  stop: {type: expr, value: 'close - low + 0.1 * atr(14)'}
  target: {type: none}
  time_stop_bars: 40        # was 20 (E2); E4 = 90
```
Chosen on design by the pre-registered rule (best mean net % at 2x among the listed variants); validation read once for E2 and once for
E4 (D7: two reads of the 2018+ window). Costs: US 2 bps a side, so 1x ~ 2x; at 5x costs E2 validation +0.831R (E4 +1.147R).

| version | design trades / win (BE) / mean R [2x] / PF / p5 | validation trades / win (BE) / mean R [2x] / PF / mean % / p5 | demo account design 1x | validation 1x / 2x, DD |
|---|---|---|---|---|
| unchanged (20) | 221 / 43% (36%) / +0.207 [+0.199] / 1.37 / +0.002 | 231 / 48% (31%) / +0.540 [+0.533] / 2.06 / +3.13 / +0.299 | +14.3%, DD -19.2% | +102.4% / +100.3%, DD -10.1% |
| E2 (40) | 220 / 37% (28%) / +0.377 [+0.368] / 1.57 / +0.103 | 229 / 40% (22%) / +0.870 [+0.863] / 2.40 / +4.75 / +0.483 | +41.2%, DD -14.2% | +229.8% / +227.1%, DD -9.4% |
| E4 (90) | 210 / 30% (16%) / +0.951 [+0.943] / 2.25 / +0.510 | 218 / 30% (14%) / +1.168 [+1.162] / 2.55 / +7.92 / +0.589 | +73.7%, DD -9.0% | +352.0% / +349.2%, DD -10.5% |

Monte Carlo, validation (5,000 day draws): E2 mean R 5/50/95 +0.494 / +0.862 / +1.263, DD at 1% -20.6 / -12.6 / -8.3%,
P(-5R first) 0.23; E4 +0.573 / +1.143 / +1.802, DD -27.4 / -16.9 / -10.9%, P 0.33; unchanged +0.298 / +0.533 / +0.798.
Without the best 5% of stocks: unchanged +0.365, E2 +0.592, E4 +0.667. By year (validation, E2 vs unchanged): better in
7 of 9 years (2018-2021, 2023-2025), level in 2026 (+0.875 vs +0.879), worse in 2022 (-0.113 vs -0.088).
**Controls (paired, 40 seeds, the same random entries run with each exit):** random entries in the same stocks earn
+0.366 (unchanged), +0.561 (E2), +0.894 (E4) on validation, so the longer hold lifts random entries by +0.19R (E2) and
+0.53R (E4) against +0.33R and +0.63R on the real signals; 37% and 35% of seeds show a lift at least as big as the real
one (control b: 17.5% and 22.5%). On design the random entries beat the real signal at 20 and 40 bars (+0.297 / +0.485 against
+0.207 / +0.377) and trail it at 90 (+0.891 against +0.951). **The gain is mostly the drift of a basket of stocks that are in the Nasdaq-100
today, not the gap signal.** Verdict: passes the pre-registered adoption tests (real mean above both control means in
validation) but is not an edge of the signal; it is evidence for a longer hold on this basket. In-sample: the 2018+ window was
read twice (E2, E4) and was read by the rule's own authors. Recommendation: wire E2 (40) at most, as a drift-capture lever,
only if Rassam accepts that.

### D2. Oversold Reversal, Harmonic PRZ: no change
Oversold E1 (no 3 ATR target): validation +0.151R vs +0.148R, no effect. Harmonic E2 (stop 3 ATR): validation +0.177R vs
+0.244R, worse. Unchanged cells: oversold design 305 trades 83% (BE 40%) +0.276R PF 7.38, validation 514 73% (53%) +0.148R
PF 2.36, p5 +0.079; harmonic design 226 +0.598R, validation 293 45% (37%) +0.244R PF 1.42 p5 +0.070.

## E. Versions (24 of 40) and what is not a version
H1-H8 hourly gates, one per rule (ABCD OFF, Gap-Down OFF, ORB OFF, Prior-Day High Break mixed, RSI-2 OFF, Squeeze Release OFF,
Sweep Reclaim mixed, VWAP Reclaim mixed). L0-L3 liquidity floors Rp 0.1 / 1 / 2 / 10 bn on the 7-rule daily book (L0 = coverage
check; the 5 bn book is the unchanged comparison). US: Gap Drift gate bull+mixed, E1 (time stop 10), E2 (40), gate+E2, E3
(60), E4 (90); Oversold Reversal gate (none excluded), E1 (no target), E2 (stop 3 ATR); Harmonic PRZ gate (none excluded),
E1 (target 8%), E2 (stop 3 ATR). Not counted (measurements): the 24 single-label hourly cell runs, the per-label cells of
every unchanged rule, the live-path replay, the 5x-cost and control runs. PREREG sha256 verified at the end; deviations D1-D7 in `DEVIATIONS.md`.
Reconciliations: my hourly "all" run equals W1's pickles trade for trade on 4 rules (|dR| 2e-16), differs on 4 (A3); my
5 bn daily run equals 14.5's G2 list (8,305 trades; 592 of 594 equal on 40 stocks); forced-entry runs equal natural runs (E4 1x +0.951 / +1.168).

## F. Regime cells of the unchanged rules
### Hourly (engine runs allowing one label; trades: mean R 1x [2x]); K = 2020-04..2023-01 untuned, A = 2024-12..2026-11 tuned
| rule | K all | K bull | K mixed | K bear | A all | A bull | A mixed | A bear |
|---|---|---|---|---|---|---|---|---|
| abcd-reversal | 25: +0.02 [-0.18] | 17: -0.33 [-0.54] | 1: +7.04 | 7: -0.12 [-0.30] | 24: +0.23 [-0.00] | 13: +0.51 [+0.28] | 4: +0.36 | 7: -0.35 [-0.62] |
| gap-down-reversal | 129: -0.22 [-0.37] | 103: -0.22 [-0.37] | 5: -0.57 | 21: -0.12 [-0.29] | 105: -0.11 [-0.27] | 83: -0.12 [-0.27] | 5: -0.50 | 17: +0.03 [-0.19] |
| opening-range-break | 141: -0.28 [-0.56] | 96: -0.42 [-0.70] | 5: -0.29 | 40: +0.05 [-0.21] | 125: +0.38 [+0.14] | 87: +0.33 [+0.09] | 9: -0.56 | 30: +0.81 [+0.59] |
| prior-day-high-break | 145: -0.17 [-0.43] | 100: -0.27 [-0.50] | 17: +0.88 [+0.48] | 30: -0.47 [-0.74] | 107: +0.08 [-0.13] | 73: -0.05 [-0.26] | 11: -0.58 [-0.74] | 23: +0.82 [+0.55] |
| rsi2-snapback | 367: -0.32 [-0.55] | 261: -0.33 [-0.57] | 12: +0.96 [+0.69] | 95: -0.43 [-0.65] | 302: -0.07 [-0.30] | 201: -0.01 [-0.23] | 43: -0.35 [-0.56] | 66: -0.08 [-0.33] |
| squeeze-release | 75: +0.07 [-0.17] | 48: -0.15 [-0.38] | 6: +1.36 [+1.07] | 21: +0.23 [-0.03] | 83: +0.35 [+0.10] | 51: +0.49 [+0.22] | 8: -0.54 | 24: +0.37 [+0.13] |
| sweep-reclaim | 235: -0.15 [-0.38] | 161: -0.21 [-0.43] | 16: +1.53 [+1.25] | 58: -0.45 [-0.69] | 221: +0.16 [-0.07] | 141: +0.09 [-0.12] | 33: +0.52 [+0.28] | 53: +0.14 [-0.10] |
| vwap-reclaim | 441: -0.22 [-0.47] | 285: -0.32 [-0.55] | 40: +0.92 [+0.58] | 124: -0.33 [-0.58] | 457: +0.09 [-0.14] | 302: +0.12 [-0.10] | 60: -0.14 [-0.35] | 115: +0.06 [-0.18] |

Win rate, break-even, PF, mean net %, p5, trades a year, bear episodes and Monte Carlo for every rule: `out/hourly_cells.md`,
`out/hourly_versions.md`. The mixed cells on K sit on 3 to 8 independent days (Nov 2020: 14 of 17, 15 of 16, 30 of 40 trades); on
A the same label (May-Jul 2025) gives -0.58 / +0.52 / -0.14R: the label is a rebound window, not a regime with a stable sign.
Entry-price band shows no pattern (200-500: K -0.48R, A +0.70R); not pursued. Controls (40 seeds; share of control seeds at least
the real mean): Sweep A real +0.517, (a) -0.111 (0.0), (b) -0.128 (0.025); K +1.529, (a) +1.238 (0.10), (b) +0.980 (0.075). VWAP A -0.141,
(a) -0.360 (0.10), (b) -0.293 (0.20); K +0.915 vs +0.822 (0.275) / +0.751 (0.225). PDHB A -0.582 vs (a) -0.510 (0.55), (b) -0.271 (0.925);
K +0.876 vs +0.775 / +1.026.

### US (SPY label of the signal session; mean R 1x [2x])
| rule | period | all | bull | mixed | bear |
|---|---|---|---|---|---|
| gap-drift | design | 221: +0.207 [+0.199] | 196: +0.249 | 10: +0.203 | 15: -0.336 |
| gap-drift | validation | 231: +0.540 [+0.533] | 190: +0.547 | 19: +0.524 | 22: +0.493 |
| oversold-reversal | design | 305: +0.276 [+0.273] | 155: +0.219 | 101: +0.306 | 49: +0.397 |
| oversold-reversal | validation | 514: +0.148 [+0.145] | 241: +0.108 | 162: +0.210 | 111: +0.144 |
| harmonic-prz | design | 226: +0.598 [+0.588] | 200: +0.668 | 21: +0.145 | 5: -0.294 |
| harmonic-prz | validation | 293: +0.244 [+0.244] | 255: +0.265 | 23: -0.047 | 15: +0.341 |
US costs are 2 bps a side, no fee: 2x barely moves anything; 5x on Gap Drift (validation): unchanged +0.50R, E2 +0.83R, E4 +1.15R.
Full rows (win, break-even, PF, mean %, p5, by year, Monte Carlo, accounts): `out/us_final.md`.

### IDX live universe 2026-12-11
833 stocks traded in 20 sessions; 20-session value traded a session >= 0.1 bn: 617; >= 1 bn: 310; >= 2 bn: 236; >= 5 bn: 156; >= 10 bn: 106.

## G. Finalists (3) and the paper-route verdict (versions tried before each: 24)
1. **Sweep Reclaim, mixed only.** Design (K) 16 trades on 3 independent days fails the >= 30 trades / >= 20 event days test.
   Validation passes trades (33), mean R, 2x, PF 2.17, best-5%-of-stocks (+0.149), control (a), but the evidence is two rebounds and p5 is -0.18.
   Not a paper-route candidate.
2. **Gap Drift time stop 40 (E2).** Design p5 +0.103, PF 1.57, but real +0.377R is below the random-entry controls (+0.485 / +0.412);
   validation real above both controls (+0.870 vs +0.561 / +0.462) but the uplift over the unchanged exit is no larger than the
   random entries' (37% / 17.5% of seeds as large). Survivor basket. Not a paper-route candidate as an edge.
3. **Gap Drift time stop 90 (E4, D7 design pick).** Design +0.951R vs controls +0.891 / +0.760 (45% / 35% of seeds at least
   as good); validation +1.168R vs +0.894 / +0.740; win 30% against 14% break-even; demo account validation +352% (DD -10.5%)
   against +102%. Same basket-drift reading. Not a paper-route candidate.
None is "profitable" under the PREREG test (hourly p5 < 0; the US controls are not beaten significantly).

## H. Not tested, and why
Other hourly windows (none on disk) and a held-out hourly window for the gate; `regime("us")` in the DSL (src change);
a survivor-free US universe (no point-in-time Nasdaq-100 list on disk); a price floor (adjusted prices distort history:
split-adjusted old prices read far too low); minute data; the live bot itself (no Play, no scan CLI: A1 is a replay of
`scan.evaluate` and `bot.candidates` on W1's panel); the daily book's per-episode tables (14.5 has them; my base run equals its list).
No fault found in `idx-recovery-leaders.yaml` itself (its near-miss exposure is A1).
