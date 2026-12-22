"""Put money in Hyperliquid vaults picked on their past only. Universe: every public vault that ever moved $1,000, dead ones included.

Index: each stored step earns change in profit over equity. Money in and out inside a step is not dated, so the base case divides a gain by
the larger of equity before and after flows and a loss by their mean; the harsh case divides a loss by the smaller (at least a quarter of the larger).
Followers pay the leader 10% of profit (charged on every month that wins, which is harsher than a high-water mark)."""
import json, sys, numpy as np, pandas as pd, pathlib
D = pathlib.Path(__file__).parent / "data"; DAY = 86400e3
GRID = pd.date_range("2023-09-01", "2026-12-21", freq="7D"); G = GRID.asi8 / (1e6 if GRID.unit == "ns" else 1e3 if GRID.unit == "us" else 1)
def load(src="vault_hist.jsonl"):
    out, seen = [], set()
    for l in open(D / src):
        v = json.loads(l)
        if v["a"] in seen: continue
        seen.add(v["a"]); a = np.array(v["all"]["accountValueHistory"], float); p = np.array(v["all"]["pnlHistory"], float)
        if len(a) < 4 or len(a) != len(p): continue
        t, e, q = a[:, 0], np.maximum(a[:, 1], 0), p[:, 1]; dp = np.diff(q); e0, e1 = e[:-1], np.maximum(e[1:] - dp, 0)
        lo, hi, mid = np.minimum(e0, e1), np.maximum(e0, e1), (e0 + e1) / 2
        f = lambda d: np.where(hi < 500, 0, np.clip(np.divide(dp, np.maximum(d, 500)), -1, 5))
        r = np.where(dp > 0, f(hi), f(mid)); h = np.where(dp > 0, f(hi), f(np.maximum(lo, hi / 4)))
        out.append(dict(v, t=t, e=e, r=r, h=h))
    return out
def grid(V):
    """At each weekly date: what was stored by then (features), and the index at that date read off a straight line (for measuring only)."""
    N, M = len(V), len(G); I = np.full((N, M), np.nan); J = I.copy(); E = I.copy(); K = I.copy(); LAST = np.full((N, M), -1)
    for i, v in enumerate(V):
        li, lj = np.r_[0, np.cumsum(np.log(np.maximum(1 + v["r"], 1e-4)))], np.r_[0, np.cumsum(np.log(np.maximum(1 + v["h"], 1e-4)))]
        s = G >= v["t"][0]; I[i, s] = np.interp(G[s], v["t"], li); J[i, s] = np.interp(G[s], v["t"], lj)
        k = np.searchsorted(v["t"], G, "right") - 1; ok = k >= 0; LAST[i] = k; E[i, ok] = v["e"][k[ok]]; K[i, ok] = li[k[ok]]; v["li"] = li
    return I, J, E, K, LAST
