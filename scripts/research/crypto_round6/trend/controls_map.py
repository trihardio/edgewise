"""The two random-entry checks with 200 draws, from the version's exit map (each entry = one engine trade; the map's
outcomes are verified against full engine runs in verify.py and controls.verify).

any day : every real trade is replaced by the same coin on a random eligible signal day of the same window
          (member month, the version's regime true, finite stop); the coin-level rules are not required.
same day: every real trade is replaced by a random OTHER coin eligible on the same signal day.
Percentile = share of the 200 draw means below the real mean R."""

from __future__ import annotations

import numpy as np
import pandas as pd

import fast as F
import space as P


def draws(v: dict, T: pd.DataFrame, which: str, n: int = 200, seed: int = 11) -> dict:
    v = P.full(v)
    rng = np.random.default_rng(seed)
    R, _ = F.exit_arrays(P.exit_cfg(v))
    ok = F.base_mask(v) & F.in_window(F.ET, which, v)
    pool = pd.DataFrame({"sym": F.SYMA[ok], "t": F.TT[ok], "r": R[ok]})
    by_sym = {s: g.to_numpy() for s, g in pool.groupby("sym")["r"]}
    by_day = {t: (g["sym"].to_numpy(), g["r"].to_numpy()) for t, g in pool.groupby("t")}
    real = float(T["r"].mean())
    A = np.empty((n, len(T)))
    for j, s in enumerate(T["symbol"]):
        a = by_sym[s]
        A[:, j] = a[rng.integers(len(a), size=n)]
    any_m = A.mean(axis=1)
    cols, miss = [], 0
    for s, t in zip(T["symbol"], T["sig_t"], strict=True):
        syms, rs = by_day[t]
        o = rs[syms != s]
        if len(o) == 0:
            miss += 1
            continue
        cols.append(o[rng.integers(len(o), size=n)])
    B = np.column_stack(cols)
    same_m = B.mean(axis=1)
    return {"real": round(real, 4), "any_pct": round(100 * float((any_m < real).mean()), 1),
            "any_mean": round(float(any_m.mean()), 4), "any_p95": round(float(np.percentile(any_m, 95)), 4),
            "same_pct": round(100 * float((same_m < real).mean()), 1), "same_mean": round(float(same_m.mean()), 4),
            "same_p95": round(float(np.percentile(same_m, 95)), 4), "same_no_peer": miss, "trades": len(T)}
