"""Basis search: a finalist against what was there before, on validation.
- Parents (real engine, every panel coin): the share of the finalist's validation trades whose entry falls inside a
  Donchian v3 or a Crash Rebound v2 trade on the same coin (strategies/crypto-trend-donchian-v3.yaml,
  strategies/crypto-crash-rebound-v2.yaml, read only).
- Funding: each premium condition swapped for its funding() twin at the same training frequency (the threshold is
  the funding feature's quantile that fires as often on training rows as the premium condition did); the twin's
  validation trades (fast path), the share of the finalist's trades it also takes (same coin, same signal day), and
  the Pearson / Spearman correlation of the premium feature with its funding twin on validation rows.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checks as CK  # noqa: E402
import engine_run as ER  # noqa: E402
import lib  # noqa: E402
import sim  # noqa: E402
import versions as V  # noqa: E402

PARENTS = {"donchian_v3": lib.ROOT / "strategies" / "crypto-trend-donchian-v3.yaml",
           "rebound_v2": lib.ROOT / "strategies" / "crypto-crash-rebound-v2.yaml"}
TWIN = {"bas1": "f1", "bas_h": "f1", "bas3": "f3", "bas7": "f7", "zb90": "zf90", "zb30": "zf90", "zb3_90": "zf90",
        "rb180": "rf1_180", "rb90": "rf1_180", "rb3_180": "rf180", "b_bas1": None}


def parents(spec: str, uni: str) -> dict:
    _, va = ER.sets(ER.trades(spec), uni)
    va = va[~va["x2"]]
    out = {}
    for name, p in PARENTS.items():
        pt = ER.trades(str(p))
        pt = pt[~pt["x2"]]
        hit = []
        for s, e in zip(va["symbol"], va["entry_time"], strict=True):
            q = pt[pt["symbol"] == s]
            hit.append(bool(((q["entry_time"] <= e) & (q["exit_time"] >= e)).any()))
        out[name] = {"finalist_trades": len(va), "inside_parent_trade": int(sum(hit)),
                     "share": round(float(np.mean(hit)), 3) if hit else None}
    return out


def funding_twin(P: sim.Panel, v: dict) -> dict:
    train = P.can & np.r_[P.window("train")[1:], False]
    val = P.can & np.r_[P.window("val")[1:], False]
    conds, corr = [], {}
    for c in v["conds"]:
        f, op, t = c
        tw = TWIN.get(f)
        if tw is None:
            conds.append(c)
            continue
        q = float(np.nanmean(V.cond_mask(P, c)[train] / 1.0))          # how often the premium condition fires
        x = P.X[tw][train]
        x = x[np.isfinite(x)]
        thr = float(np.quantile(x, q if op == "<" else 1 - q))
        conds.append([tw, op, thr])
        a, b = P.X[f][val], P.X[tw][val]
        ok = np.isfinite(a) & np.isfinite(b)
        corr[f"{f}~{tw}"] = {"pearson": round(float(np.corrcoef(a[ok], b[ok])[0, 1]), 3),
                             "spearman": round(float(pd.Series(a[ok]).corr(pd.Series(b[ok]), method="spearman")), 3),
                             "train_freq": round(q, 4), "twin_threshold": thr}
    w = {**v, "conds": conds}
    tk, R, _ = CK.taken(P, v)
    tv = CK.in_set(P, tk, v["uni"], "val")
    tk2, R2, _ = CK.taken(P, w)
    tv2 = CK.in_set(P, tk2, v["uni"], "val")
    both = np.intersect1d(tv, tv2)
    return {"twin_conds": conds, "corr": corr, "twin_val": CK.basic(P, tv2, R2),
            "share_of_finalist_taken_by_twin": round(len(both) / len(tv), 3) if len(tv) else None,
            "finalist_r_shared": float(R[both].mean()) if len(both) else None,
            "finalist_r_not_shared": float(R[np.setdiff1d(tv, both)].mean()) if len(np.setdiff1d(tv, both)) else None}
