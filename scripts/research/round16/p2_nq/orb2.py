"""S2 = W1's O1g4 (opening-range break, Form A, cost cap 10%): "candidate, not a finalist". Phase 2 levers.

O1 (W1 fams.orb, form A, n = 5): the first 5-minute bar (09:30-09:34) closes above its open -> long at the 09:35 open
(market, next bar after the decision bar), stop one tick below the 5-minute low, target rr x risk (10R), flat at
16:00. Down bar: short mirror. Doji: none. g4: dropped unless 2 x cost / risk <= cap (risk = |09:34 close - stop|).
Simulator: lit_amd sim.py through W1 common.run (costs NQ 0.3625 pt, ES 0.295 pt a side; x cost_mult).
Levers (defaults = O1g4 exactly): cap, rr, w_long / w_short / w_inst / w_regime / vt (size weights, column w),
be_at_r (sim.py manage: stop to entry once a close is +k R), n (opening-range minutes), max_hold (minutes),
body_min (skip when the first n-minute bar's |close - open| < body_min x its range).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

import base as B

C = B.C
import fams as F  # noqa: E402
import sim  # noqa: E402

DEFAULT = dict(cap=0.10, rr=10.0, n=5, w_long=1.0, w_short=1.0, w_inst=None, w_regime=None, vt=False,
               be_at_r=None, max_hold=None, body_min=None, w_pday_with=None)


def build(inst: str, f, p: dict) -> list:
    c = B.bars(inst).close.to_numpy(float)
    cs = C.cost_side(inst)
    g = C.grid(inst)
    n = p["n"]
    body = (abs(g["close"][:, n - 1] - g["open"][:, 0])
            / (np.nanmax(g["high"][:, :n], 1) - np.nanmin(g["low"][:, :n], 1)))
    day_of = {int(g["P"][d, n - 1]): d for d in range(len(g["days"])) if g["P"][d, n - 1] >= 0}
    sigs = []
    for s in F.orb(inst, p["n"], "A", f, rr=p["rr"]):
        ref = c[s.i]
        risk = abs(ref - s.stop)
        if not (risk > 0 and 2 * cs(ref) / risk <= p["cap"]):
            continue
        if p["body_min"] is not None and not body[day_of[s.i]] >= p["body_min"]:
            continue
        if p["max_hold"] is not None:
            s.max_hold = pd.Timedelta(minutes=p["max_hold"])
        sigs.append(s)
    return sigs


def run(params: dict | None = None, end=B.DESIGN_END, cost_mult: float = 1.0, start=None) -> pd.DataFrame:
    """Both instruments, sessions in [start, end) (design by default; validation only after FREEZE.md)."""
    p = dict(DEFAULT, **(params or {}))
    parts = []
    for inst in B.INSTS:
        def f(i, d, _end=end, _start=start):
            day = C.grid(i)["days"][d]
            return (_end is None or day < _end) and (_start is None or day >= _start)
        manage = {"be_at_r": p["be_at_r"]} if p["be_at_r"] is not None else None
        tr = C.run(inst, build(inst, f, p), cost_mult=cost_mult, manage=manage)
        if len(tr):
            tr = tr[tr.filled].copy() if "filled" in tr else tr
            tr["inst"] = inst
            w = np.where(tr.side.to_numpy() > 0, p["w_long"], p["w_short"])
            if p["w_inst"]:
                w = w * p["w_inst"].get(inst, 1.0)
            tr["w"] = w
            parts.append(tr)
    if not parts:
        return pd.DataFrame()
    t = B.label(pd.concat(parts, ignore_index=True))
    return B.apply_weights(t, None, p["w_regime"], p["vt"], p["w_pday_with"])


if __name__ == "__main__":
    import json
    import warnings
    warnings.filterwarnings("ignore")
    np.seterr(all="ignore")
    t = run()
    d = B.pick(t, "design")
    print(json.dumps(dict(n=len(d), mean_r=round(float(d.r.mean()), 4), by_inst=d.groupby("inst").size().to_dict(),
                          cols=list(t.columns)[:30])))
    t.to_parquet(B.OUT / "v0_O1g4_design.parquet")
