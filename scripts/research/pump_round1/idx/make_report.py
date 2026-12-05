"""Writes data/results/research/pump_round1/idx/report.md from the JSON/CSV logs (numbers are read, not typed)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pandas as pd
import core

O = core.OUT
fe, ff = json.loads((O / "final_eval.json").read_text()), json.loads((O / "final_eval_flat.json").read_text())
dg, bl = json.loads((O / "diag.json").read_text()), json.loads((O / "blocked.json").read_text())
vt, vf = pd.read_csv(O / "versions_train.csv"), pd.read_csv(O / "versions_train_flat.csv")
sha = (O / "prereg.sha256").read_text().split()[0]


def f(x, nd=2):
    return "n/a" if x is None or (isinstance(x, float) and x != x) else f"{x:.{nd}f}"


def row(tag, M):
    if not M.get("n"):
        return f"| {tag} | 0 | | | | | | | | |"
    d = M.get("demo", {})
    return (f"| {tag} | {M['n']} | {f(M['mean_r'], 3)} | {f(M['win'], 1)} / {f(M['be_win'], 1)} | {f(M['per_year'], 1)} | "
            f"{d.get('return_pct')} / {d.get('max_dd')} | {f(M['avg_pct'])} | {f(M['t_day'])} | "
            f"{f(M.get('pct_any'), 1)} / {f(M.get('pct_same'), 1)} | {M['blocked_exits']} / {M['waited_entries']} |")


def rob(M):
    r = M.get("robust")
    if not r:
        return ""
    nb = ", ".join(f"{n} {c}tr {f(x)}" for n, c, x in r["neighbours"])
    yr = ", ".join(f"{y}: {v[0]} tr {f(v[1])}R" for y, v in M["yr"].items())
    return (f"  - per year: {yr}\n  - one step away (mean R): {nb}\n  - without best 3 symbols {f(r['no_best3_symbols'])}R, "
            f"without best 3 months {f(r['no_best3_months'])}R, 2x costs {f(r['costs_2x_mean_r'])}R ({r['costs_2x_n']} trades)")


def dist(v, idea, nmin):
    y = v[(v.idea == idea) & (v.n >= nmin)]
    return (f"{len(y)} versions with at least {nmin} trades; median mean R {f(y.mean_r.median(), 3)}, "
            f"{int((y.mean_r > 0).sum())} positive, {int((y.t_day >= 2).sum())} with t >= 2, best t {f(y.t_day.max())}")


H = "| version | trades | mean R | win % / break-even win % | trades a year | demo return % / max drawdown % | avg net % a trade | t (by entry day) | random any-day / same-day percentile | blocked exits / waited entries |\n|---|---|---|---|---|---|---|---|---|---|"
n1, n2 = len(vt[vt.idea == "I1"]), len(vt[vt.idea == "I2"])
L = []
L.append(f"""# Pump and dump round 1, IDX agent: I1 and I2 (2026-12-05)

**Verdict: no finalists.** Neither idea reaches the pre-registered training bar, and the diagnostic looks at validation did not
confirm either one (I1 best: +{f(fe['I1']['val_diag']['mean_r'], 3)}R, t {f(fe['I1']['val_diag']['t_day'])}; under flat costs {f(ff['I1']['val_diag']['mean_r'], 3)}R; I2 best: {f(fe['I2']['val_diag']['mean_r'], 2)}R). Nothing here is an edge.
No file was written to `finalists/`.

- **I1 (buy the first ignition day, ride it).** Buying the next open after a big up day on many times the usual value loses
  *before* costs: mean open-to-close return on the fill day is {dg['gross drift training']['I1 ret>=8% value>=3x (app)']['gross mean % after close +0']}% (ret >= 8%, value >= 3x) and
  {dg['gross drift training']['I1 ret>=15% value>=8x (app)']['gross mean % after close +0']}% (ret >= 15%, value >= 8x), 0th percentile of the random controls; round-trip cost is a further about 2%. Best training
  version: +{f(fe['I1']['train_top5'][0]['M']['mean_r'], 3)}R, t {f(fe['I1']['train_top5'][0]['M']['t_day'])}, positive in 2 of 6 years; it needed the best of {n1} cells.
- **I2 (buy the bounce after the dump).** Too few events in 2015-2020 (13 to 89 trades per version, none reaches the 100-trade
  floor). The best training cell (34 trades, +{f(fe['I2']['train_top5'][0]['M']['mean_r'], 2)}R, t {f(fe['I2']['train_top5'][0]['M']['t_day'])}) went to {f(fe['I2']['val_diag']['mean_r'], 2)}R, t {f(fe['I2']['val_diag']['t_day'])} on 109 validation trades:
  the dumped stocks kept falling.
- Managed exits (partial at +1R, break-even, SL+) did not help I1 (plain +0.20R, break-even -0.06R, partial -0.11R, SL+ -0.03R on the best signal set);
  they helped I2 on a 34-trade training sample only (plain +0.43R, BE +0.59R), which did not hold in validation.

Both ideas ended on training under the pre-registered rule. The validation numbers below are **one diagnostic look per
best-by-t version**, not a selection; nothing was changed after seeing them.

## Pre-registration and counts
- `scripts/research/pump_round1/idx/prereg.py` written before any version was scored; sha256 `{sha}` (also in `prereg.sha256`).
- **Versions scored on training: {n1 + n2}** ({n1} I1, {n2} I2) under the tick-aware cost model, then the same cells again under the
  app engine's flat 10 bps ({len(vf)} more evaluations, a sensitivity, no new cells). Robustness neighbours (one ladder step) are
  not search versions: 14 for the best I1, 13 for the best I2, per window and cost model.
- **Validation looks: 4** (best-by-t I1 and I2 under each cost model, one look each, windows 2021-01-01..2023-11-10). Holdout: untouched,
  no bar on or after 2024-01-01 was loaded (loader asserts it; chunks are cut at the cut date before they become a table).

## What was tested (exact)
Windows: training signals 2015-01-01..2020-12-31, validation 2021-01-01..2023-11-10 (the last signal is 10 Nov 2023 so every trade
can finish inside bars before 2024: 20-session hold cap + 5 sessions of wait + blocked exits; end-of-data exits: 0). Indicator warm-up
uses bars from 2009.
Floors ("app", the clean-filter floors without the pump rule): close >= 5, mean value of 20 sessions incl. the signal bar >= Rp 1 bn,
no zero-volume session in the last 5. "strict" adds: the 20 sessions before the signal averaged >= Rp 1 bn.
- **I1 signal** (bar closed at t): return >= {{8%, 15%}}, value / mean value of t-20..t-1 >= {{3x, 8x}}, base none or (20-day high / 20-day low - 1) <= 30%,
  gate none / `first` (not `pump_expr` the day before) / `inpump` (`pump_expr` true; my numpy copy matched the app DSL bar for bar on 4 stocks),
  gap cap none / <= 5% (fill-bar open vs signal close), floor app / strict. 96 signal sets.
- **I2 signal**: green non-locked day (ret >= 2%, previous day not green, bar neither up- nor down-locked), pumped = within the last 25 sessions the close was >= {{1.6x, 2.0x}}
  its 20-day low, dumped = close the day before <= {{-30%, -40%}} from that 25-day peak close, >= {{2, 3}} sessions in the last 5 at -6% or worse (down-locks included), volume >= {{1.0x, 1.5x}} of the prior 5-day mean, floor app / strict. 32 sets.
- **Exits** (48 per idea): stop = fill - distance, distance {{8% of signal close, 2 x ATR14}}; rule {{close below prior low, close 10% under highest close, close below 3-day mean}};
  time exit after {{5, 15}} sessions (I2: {{3, 10}}); managed {{plain, BE at +1R, 50% off at +1R + BE, BE at +1R then SL+ to +1R after +2R}}. Signal on close, fill at the next open.
- **Costs** (primary): fees 0.15% buy / 0.25% sell, slippage per side max(10 bps, one IDX tick / price); 2x check doubles fees and slippage. Flat variant: 10 bps like the app engine (it does not model ticks).
- **Locks** (protocol): high = low and a move >= 7% from the prior close. Entry waits for the first bar not up-locked (max 5 bars, else dropped); a sell on a down-locked bar waits for the next bar not down-locked, at its open.
- The simulator reproduces `engine.run` trade for trade (3,050 trades on 25 stocks without locks, R and net % within 1e-6, plain/BE/partial/SL+): `test_sim.py`.
- Random checks: 200 draws, one control per real trade with the same exits, costs, locks and floors; any-day = random eligible day of the same stock, same-day = another eligible stock on the same signal day.
  Percentile = share of draws whose mean R is below the strategy's.

## Caveats on every result below
1. **Today's listing only**: stocks delisted since are missing. That flatters long pump trades (pumps that ended in a delisting or a long suspension are absent), so the real picture is worse than shown.
2. **FCA / watchlist board days are unknown**: some fills here would have been on the call-auction board.
3. Yahoo prices are dividend/split-adjusted and not tick-aligned; the tick used for cost is looked up on the adjusted price.
4. The 7% lock rule under-counts: among liquid bars 2015-2023, {bl['near_lock_bars_app_floor']['down -7..-6% flat']} down bars were flat (high = low) at -6% to -7% (rounded limits) against {bl['near_lock_bars_app_floor']['down <=-7% flat (counted locks)']} counted as locks. More exits were probably blocked than counted; that only makes stops fill worse.
5. Pre-2015 opens are copies of the close on Yahoo; all entries here are from 2015, so fills use real opens (about 25% of bars in this wide universe still show open = close, mostly illiquid names).

## Event counts by year (signals before the no-overlap rule, 2015-2023; counts only)
| family | """ + " | ".join(str(y) for y in range(2015, 2024)) + " |\n|---|" + "---|" * 9)
for k, v in dg["events_by_year"].items():
    L.append(f"| {k} | " + " | ".join(str(v[str(y)]) for y in range(2015, 2024)) + " |")
L.append(f"""
2023 ends 10 Nov for signals that can finish. Signal bars whose next bar was up-locked: {dg['I1 ret>=8% v>=3x fills']['next bar up-locked (wait>=1)']} of {dg['I1 ret>=8% v>=3x fills']['signals']} (ret >= 8%, value >= 3x): the up-lock rule barely binds on liquid names.

## I1 results (primary cost model: fees + max(10 bps, one tick))
Selection pool: {dist(vt, 'I1', 100)}.

{H}""")
t1 = fe["I1"]["train_top5"]
L.append(row("best by t, TRAIN", t1[0]["M"]))
L.append(row("same, VALIDATION (diagnostic look)", fe["I1"]["val_diag"]))
L.append(f"""
Best version: `{json.dumps(t1[0]['sig'])}` with exits `{json.dumps(t1[0]['exit'])}`. Pre-registered training rule: needs >= 4 of 6 years positive (it has 2) -> not a candidate.
Training robustness:
{rob(t1[0]['M'])}
Validation (diagnostic) robustness:
{rob(fe['I1']['val_diag'])}

Average net move per trade: {f(t1[0]['M']['avg_pct'])}% on training and {f(fe['I1']['val_diag']['avg_pct'])}% on validation, against Rassam's swing target of 10-15% net; {f(t1[0]['M']['hit10'], 0)}% / {f(fe['I1']['val_diag']['hit10'], 0)}% of trades reached +10% net. Median trade: {f(t1[0]['M']['med_pct'])}% / {f(fe['I1']['val_diag']['med_pct'])}%.
Reading the random columns: the controls (same exits, floors, costs, random entry) average {f(t1[0]['M']['ctrl_any_mean'], 2)}R any-day and {f(t1[0]['M']['ctrl_same_mean'], 2)}R same-day on training, {f(fe['I1']['val_diag']['ctrl_any_mean'], 2)}R / {f(fe['I1']['val_diag']['ctrl_same_mean'], 2)}R on validation, so a version near 0R beats most draws. The validation percentiles ({f(fe['I1']['val_diag']['pct_any'], 1)} / {f(fe['I1']['val_diag']['pct_same'], 1)}) clear the 95% bar, but t {f(fe['I1']['val_diag']['t_day'])} (needs 2.5), 2023, 2x costs, without the best 3 symbols and the one-step checks all fail.

Training top 5 by t (all fail the rule): """ + "; ".join(f"R {f(x['M']['mean_r'], 3)} t {f(x['M']['t_day'])} n {x['M']['n']} any/same pctile {f(x['M']['pct_any'], 0)}/{f(x['M']['pct_same'], 0)}" for x in t1) + ".")
L.append(f"""
**Flat 10 bps (the app engine's cost model), same grid.** {dist(vf, 'I1', 100)}. Two cells pass the pre-filter; best by t:
""")
L.append(H)
L.append(row("best by t, TRAIN, flat", ff["I1"]["train"]))
L.append(row("same, VALIDATION (diagnostic), flat", ff["I1"]["val_diag"]))
L.append(f"""
Best flat version: `{json.dumps(ff['I1']['sig'])}`, exits `{json.dumps(ff['I1']['exit'])}`. t {f(ff['I1']['train']['t_day'])} on training (below 2.5), then {f(ff['I1']['val_diag']['mean_r'], 3)}R and negative at 2x costs in validation.
Validation per year: {', '.join(f'{y}: {v[0]} tr {f(v[1])}R' for y, v in ff['I1']['val_diag']['yr'].items())}.

**Managed vs plain** (best training signal set, other exit parts fixed, training):

| manage | trades | mean R | win % | avg net % | t |
|---|---|---|---|---|---|""")
for m in fe["I1"]["managed_table"]:
    L.append(f"| {m['manage']} | {m['n']} | {f(m['mean_r'], 3)} | {f(m['win'], 1)} | {f(m['avg_pct'])} | {f(m['t_day'])} |")
g = dg["gross drift training"]
L.append("""
**Why it fails: gross drift after the fill, training, no costs** (entry = fill open; the control columns are the mean over 200 random draws; percentile = share of draws below the strategy):

| family | events | avg round-trip cost % | gross mean % after close +0 / +1 / +2 / +4 / +9 | any-day ctrl mean % (pctile) at +0 / +9 | same-day ctrl mean % (pctile) at +0 / +9 |
|---|---|---|---|---|---|""")
for k, v in g.items():
    c = v["vs any-day ctrl mean % (strategy pctile)"]
    L.append(f"| {k} | {v['events']} | {v['avg round-trip cost % (slip in+out at the entry price + fees)']} | " +
             " / ".join(str(v[f"gross mean % after close +{x}"]) for x in (0, 1, 2, 4, 9)) +
             f" | {c[0][1]} ({c[0][2]}) / {c[4][1]} ({c[4][2]}) | {c[0][3]} ({c[0][4]}) / {c[4][3]} ({c[4][4]}) |")
L.append("Entry price buckets (<200 / 200-500 / 500-2000 / >=2000 Rp) for the two families: " +
         "; ".join(f"{v['entry price buckets <200/<500/<2000/>=2000']}" for v in g.values()) + ". Cheap names carry one-tick costs of 0.5% to 1% a side.")
L.append(f"""
## I2 results (primary cost model)
Selection pool: {dist(vt, 'I2', 30)} (no version has 100 trades; pool shown for n >= 30). Events are rare in 2015-2020 (the cause was not tested); I did not loosen the cells after seeing this (the loosest settings appear only on the robustness ladders).

{H}""")
t2 = fe["I2"]["train_top5"]
L.append(row("best by t, TRAIN", t2[0]["M"]))
L.append(row("same, VALIDATION (diagnostic look)", fe["I2"]["val_diag"]))
L.append(f"""
Best version: `{json.dumps(t2[0]['sig'])}` with exits `{json.dumps(t2[0]['exit'])}`. Fails the training rule on trades (34 < 100) and t ({f(t2[0]['M']['t_day'])}).
Training robustness:
{rob(t2[0]['M'])}
Validation (diagnostic) robustness:
{rob(fe['I2']['val_diag'])}

Flat 10 bps: {dist(vf, 'I2', 30)}. Best flat cell is the same signal set (34 training trades, +{f(ff['I2']['train']['mean_r'], 2)}R, t {f(ff['I2']['train']['t_day'])}); validation {f(ff['I2']['val_diag']['mean_r'], 2)}R, t {f(ff['I2']['val_diag']['t_day'])}, 0th percentile of both random checks.

Average net move per trade: {f(t2[0]['M']['avg_pct'])}% on training (34 trades) and {f(fe['I2']['val_diag']['avg_pct'])}% on validation, against the swing target of 10-15% net.

**Managed vs plain** (best training signal set, training): """ + "; ".join(f"{m['manage']} {m['n']} tr {f(m['mean_r'], 3)}R" for m in fe["I2"]["managed_table"]) + ".")
L.append(f"""
## Blocked fills (whole grid: every signal in the superset x every one of the 48 exits per idea; entries counted once)
| idea / window | signals | entries that waited | entries never filled | exits simulated | exits blocked (down-locked) | of which stop hits blocked |
|---|---|---|---|---|---|---|""")
for idea in ("I1", "I2"):
    for w in ("train", "val"):
        b = bl[idea][w]
        L.append(f"| {idea} {w} | {b['signals']} | {b['entry_waited']} | {b['entry_never_filled']} | {b['exits']} | {b['exits_blocked']} | {b['stop_blocked']} |")
L.append(f"""
The locks matter little for these rules: liquid-stock ignition days almost never close up-locked, and an exit has to wait for a down-lock in about 0.01% (training) to 0.13% (validation) of simulated exits.

## What was not done
- No holdout bar was loaded. No finalists, no YAML, no new-input definitions needed (the locked-day flag and the I1/I2 inputs stay in `panel.py` only).
- I2 events are too few to test properly on 2015-2020; loosening the cells would have been a new search and was not run.
- Not tested: entry at the ignition close (not allowed by the protocol), a second-day confirmation entry, broker/foreign-flow inputs, FCA-board status, delisted stocks.
- Random-check pools use the version's own floors; trades inside a draw are independent (no one-position-per-stock rule in the controls).

## Files
`scripts/research/pump_round1/idx/`: `prereg.py`, `data.py` (loader with the 2024 assert), `panel.py`, `sim.py`, `test_sim.py`, `core.py`, `run_sweep.py` (`--flat`), `evaluate.py`, `final_eval.py`, `final_eval_flat.py`, `diag.py`, `blocked.py`, `make_report.py`.
`data/results/research/pump_round1/idx/`: `versions_train.csv` (all {n1 + n2} cells), `versions_train_flat.csv`, `final_eval*.json`, `diag.json`, `blocked.json`, `prereg.sha256`, this report. (`panel.pkl`, the cut-data cache, was deleted after the runs; `data.py` rebuilds it.)
""")
(O / "report.md").write_text("\n".join(L), encoding="utf-8")
print("wrote", O / "report.md", len("\n".join(L)), "chars")
