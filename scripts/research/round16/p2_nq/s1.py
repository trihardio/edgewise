"""S1 = I1g3 noise-band intraday momentum, NQ + ES pooled, with the phase 2 levers (im2.py + base.apply_weights).

A version = one dict: im2 parameters (w_long, w_short, gap_lo, gap_w, hard_stop, be_after, last_entry, ...) plus
runner weights w_inst {"ES": x}, w_regime {"mixed": x}, vt (bool). {} = v0 = W1's I1g3 exactly.
"""

from __future__ import annotations

import pandas as pd

import base as B
import im2
import im_rule

RUNNER_KEYS = ("w_inst", "w_regime", "vt", "w_pday_with")


def run(params: dict | None = None, end=B.DESIGN_END, cost_mult: float = 1.0, start=None,
        forced: dict | None = None) -> pd.DataFrame:
    p = dict(params or {})
    rk = {k: p.pop(k) for k in RUNNER_KEYS if k in p}
    parts = []
    for inst in B.INSTS:
        q = dict(p, cost_side=B.COST[inst] * cost_mult, skip_dates=im_rule.cme_expiry_weeks())
        if forced is not None:
            q["forced"] = forced.get(inst, {})
        tr = im2.run(q, B.bars(inst), start, end)
        if len(tr):
            tr["inst"] = inst
            parts.append(tr)
    if not parts:
        return pd.DataFrame()
    t = B.label(pd.concat(parts, ignore_index=True))
    return B.apply_weights(t, rk.get("w_inst"), rk.get("w_regime"), rk.get("vt", False), rk.get("w_pday_with"))
