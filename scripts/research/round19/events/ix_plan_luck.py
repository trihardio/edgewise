import sys, pandas as pd, numpy as np, ix
from ix_plan_roll import *
L, V, P20 = m["val20"].values, m["ret"].rolling(60, min_periods=20).std().values, (C / C.shift(20) - 1).values; rng = np.random.default_rng(7); full = D[D >= pd.Timestamp("2023-07-20")]
def twins(f, n=10):
    i = pre(f); out = []
    for a, c in zip(i, f.code):
        j = cols[c]
        if not (L[a, j] >= 1e9): continue
        d = np.abs(np.log(L[a] / L[a, j])) / 1.5 + np.abs(np.log(V[a] / V[a, j])) / .5 + np.abs(MA[a] - MA[a, j]) / .15 + np.abs(P20[a] - P20[a, j]) / .2; d[j] = 99; d[~np.isfinite(d) | (L[a] < 1e9) | ~(MA[a] > .05)] = 99; out.append(np.argsort(d)[:n])
    return out, f[[bool(L[a, cols[c]] >= 1e9) for a, c in zip(i, f.code)]]
for v in ((.05, False, 60, .25, 20), (.05, True, 60, .25, 20), (.05, False, 90, .25, 10), (.05, False, 60, None, 20)):
    f, g, h, tr, sl = v; F = filt(q, f); T, F2 = twins(F); real = ix.stat(run(q, v)[0].reindex(full).fillna(0)); B = []
    for b in range(150):
        z = F2.assign(code=[codes[t[rng.integers(len(t))]] for t in T]); r, _ = ix.book(m, z, h, sl, trail=tr, gate=G if g else None); B.append(ix.stat(r.reindex(full).fillna(0)))
    cg = np.array([s["cagr"] for s in B]); sh = np.array([s["sharpe"] for s in B]); Y = {y: np.round(np.median([s["years"][y] for s in B]), 1) for y in (2024, 2025, 2026)}
    print(v, "real", real["cagr"], real["sharpe"], real["years"], "| twins median", np.median(cg), "95th", np.round(np.percentile(cg, 95), 1), "max", cg.max(), "sharpe med", np.median(sh), "95th", np.round(np.percentile(sh, 95), 2), Y, "beaten by", (cg >= real["cagr"]).sum(), "of 150")
    r2 = run(q, v, cost=2.0)[0].reindex(full).fillna(0); print("   2x cost", ix.stat(r2)["cagr"], ix.stat(r2)["sharpe"])
