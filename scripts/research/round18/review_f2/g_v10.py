"""v10 on the same two windows with round 17's own unchanged code and panel (Yahoo, 15 seeds, median)."""
import sys, json, pathlib; H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1] / "round17/idx"))
import numpy as np, pandas as pd, lib as L17
_o = pd.read_parquet; pd.read_parquet = lambda p, **k: _o(p, **{**k, "filters": (k.get("filters") or []) + [("day", ">=", pd.Timestamp("2018-06-01"))]}) if "w1_idx_bear" in str(p) else _o(p, **k)
from v10 import *
m = load(True); f = feats(m); P = prep(m); o = {}
for un, U in (("5bn", m["liq"]), ("1bn", m["liq"] | m["mid"])):
    sg = v10_signals(m, P, U, m["bull"])
    for w, a, b in (("design", "2021-04-01", "2025-01-01"), ("sealed", "2025-01-02", "2026-12-12")):
        if un == "1bn": pd.concat([run_v10(P, sg, a, b, seed=s)[0].pct_change() for s in range(15)], axis=1).mean(axis=1).rename("r").to_csv(H / f"out/v10_{w}.csv")
        for k in (1, 2):
            z = [run_v10(P, sg, a, b, seed=s, k=k)[0] for s in range(15)]; q = []
            for e in z: r = e.pct_change().dropna(); q.append([100 * ((e.iloc[-1] / 1e8) ** (245 / len(e)) - 1), r.mean() / r.std() * 245 ** .5, 100 * (e / e.cummax() - 1).min()])
            o[f"{un}_{w}_{k}x"] = [round(float(v), 2) for v in np.median(q, axis=0)] + [str(z[0].index[-1].date())]
json.dump(o, open(H / "out/v10.json", "w"), indent=0); print(o)
