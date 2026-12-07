"""Checker: block bootstrap of the LDS holdout trades (claim 2), own design.

Blocks = calendar weeks (Monday start) of entry, 2024-07-01 to the week of 2026-11-27, empty weeks included (126).
A path draws 104 weeks with replacement. Each block keeps its trades' daily marks (R at each close, final R from the
exit day on). Every trade in block k risks f x the path's marked equity at the close before the block's Monday.
Equity(t) = 1 + sum_k risk_k x profile_k(t - 7k); max drawdown over every daily close, tail included until all exits.
Edge halved: every trade's final R minus half the mean R (variant `halved_at_entry`: the shift is taken on the entry
day, so it also deepens the open marks). 10,000 paths, fixed seed. Needs lds_marks.json from lds_check.py.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parents[4] / "data" / "results" / "research" / "crypto_round11" / "checker"
A = pd.DataFrame(json.loads((OUT / "lds_marks.json").read_text()))
A["entry_time"] = pd.to_datetime(A["entry_time"], utc=True)
MEAN = float(A["r"].mean())
W0 = pd.Timestamp("2024-07-01", tz="UTC")
NW = (pd.Timestamp("2026-11-27", tz="UTC") - W0).days // 7 + 1
A["wk"] = (A["entry_time"] - W0).dt.days // 7
A["off"] = (A["entry_time"] - W0).dt.days % 7
L = int((A["off"] + A["marks"].map(len)).max()) + 2


def profiles(shift: float, at_entry: bool) -> np.ndarray:
    P = np.zeros((NW, L))
    for x in A.itertuples():
        m = np.asarray(x.marks, float) - (shift if at_entry else 0.0)
        n = len(m)
        P[x.wk, x.off:x.off + n] += m
        P[x.wk, x.off + n:] += x.r - shift
    return P


def run(P: np.ndarray, f: float, weeks: np.ndarray, paths: int = 10_000, nweeks: int = 104, seed: int = 7) -> dict:
    rng = np.random.default_rng(seed)
    inc = np.diff(np.concatenate([np.zeros((len(P), 1)), P], axis=1), axis=1)
    H = 7 * nweeks + L
    tot = np.zeros((paths, H))
    E = np.ones(paths)
    pick = rng.choice(weeks, size=(paths, nweeks))
    for k in range(nweeks):
        if k:
            E = E + tot[:, 7 * (k - 1):7 * k].sum(1)
        tot[:, 7 * k:7 * k + L] += (f * E)[:, None] * inc[pick[:, k]]
    eq = 1 + np.cumsum(tot, axis=1)
    dd = 1 - eq / np.maximum.accumulate(np.maximum(eq, 1.0), axis=1)
    mdd = dd.max(1)
    two_y = eq[:, 7 * nweeks - 1]
    return {"dd95_pct": round(100 * float(np.quantile(mdd, 0.95)), 1), "dd50_pct": round(100 * float(np.median(mdd)), 1),
            "p_dd_ge_25": round(100 * float((mdd >= 0.25).mean()), 1),
            "yearly_median_pct": round(100 * (float(np.median(np.sqrt(np.maximum(two_y, 0)))) - 1), 1)}


def selftest() -> None:
    # one block, one trade worth -1R at the exit on day 0, f = 10%: one path of two weeks -> equity 0.9, 0.81
    global A, L
    keep = A, L
    A = pd.DataFrame({"wk": [0], "off": [0], "marks": [[]], "r": [-1.0]})
    L = 2
    P = profiles(0.0, False)
    r = run(P[:1], 0.10, np.array([0]), paths=1, nweeks=2)
    assert abs(r["dd95_pct"] - 19.0) < 1e-9, r
    A, L = keep


if __name__ == "__main__":
    selftest()
    allw = np.arange(NW)
    busy = np.array(sorted(A["wk"].unique()))
    res = {"design": __doc__.split("\n\n")[1].replace("\n", " "), "trades": len(A), "mean_r": round(MEAN, 4),
           "weeks_calendar": int(NW), "weeks_with_entries": len(busy)}
    for name, shift, at_entry in (("measured", 0.0, False), ("halved", MEAN / 2, False), ("halved_at_entry", MEAN / 2, True)):
        P = profiles(shift, at_entry)
        for f in (0.01, 0.015):
            res[f"{name}_{100 * f:g}pct"] = run(P, f, allw)
            res[f"{name}_{100 * f:g}pct_busy_weeks_only"] = run(P, f, busy)
    (OUT / "lds_mc.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "design"}))
