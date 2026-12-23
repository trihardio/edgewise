"""Matched forward return of every fresh event in an eligible stock, entry at the open of session k -> data/meas.parquet"""
import numpy as np, pandas as pd
from pathlib import Path
H = Path(__file__).parent / "data"; z = np.load(H / "p.npz"); R = z["R"].copy(); O = z["O"]; P = z["P"]; MC, Pf, DV, sd, m126, SRC, LAST = (z[k] for k in ("MC", "Pf", "DV", "sd", "m126", "SRC", "LAST")); T, N = R.shape
print("days with a fall over 80%:", int((R < -.8).sum())); R[R < -.8] = 0; R = np.clip(R, None, 5); C = np.cumsum(np.log1p(R.astype("f8")), 0)
EL = (MC >= 3e8) & (Pf >= 3) & ((DV >= 2e6) | ((SRC == 0) & ~np.isfinite(DV))) & np.isfinite(sd)
e = pd.read_parquet(H / "ev.parquet"); e = e[(e.since > 21) & (e.k > 130)]; u = e[["i", "k"]].drop_duplicates(); u = u[EL[u.k.values - 1, u.i.values] & (LAST[u.i.values] >= u.k.values)].sort_values(["k", "i"]).reset_index(drop=True); print("event days", len(u))
hs = (42, 63, 84); X = {h: np.full(len(u), np.nan) for h in hs}; G = {h: np.full(len(u), np.nan) for h in hs}; st = np.full(len(u), -1); g0 = u.groupby("k").indices
q = lambda x, n: np.minimum((pd.Series(x).rank(pct=True, method="first").values * n).astype(int), n - 1)
for k, rows in g0.items():
    el = np.flatnonzero(EL[k - 1] & (LAST >= k)); ok = np.zeros(len(el), bool); base = np.full(len(el), np.nan); s = np.full(len(el), k)
    y = (SRC[el] == 1) & np.isfinite(O[k, el]) & (O[k, el] > .3) & (O[k, el] < 3); base[y] = C[k, el[y]] + np.log(O[k, el[y]])
    for n in np.flatnonzero(SRC[el] == 0):
        f = np.flatnonzero(np.isfinite(P[k:k + 4, el[n]])); 
        if len(f) and k + f[0] <= LAST[el[n]]: s[n] = k + f[0]; base[n] = C[s[n], el[n]]
    ok = np.isfinite(base); m = np.where(np.isfinite(m126[k - 1, el]), m126[k - 1, el], 0)
    gr = q(sd[k - 1, el], 5) * 9 + q(MC[k - 1, el], 3) * 3 + q(m, 3); pos = np.full(N, -1); pos[el] = np.arange(len(el)); a = pos[u.i.values[rows]]; st[rows] = np.where(ok[a], s[a], -1)
    M = np.zeros((45, len(el))); M[gr[ok], np.flatnonzero(ok)] = 1; cnt = M.sum(1)
    for h in hs:
        ex = np.minimum(k + h - 1, LAST[el[a]]); full = np.minimum(k + h - 1, T - 1); ex = np.minimum(ex, full)
        for x in np.unique(ex):
            r = np.exp(C[x, el] - base) - 1; r = np.where(ok, np.clip(r, None, 3), 0); mu = M @ r / np.maximum(cnt, 1); w = ex == x
            X[h][rows[w]] = np.where(ok[a[w]], np.exp(C[x, el[a[w]]] - base[a[w]]) - 1, np.nan); G[h][rows[w]] = np.where(cnt[gr[a[w]]] >= 5, mu[gr[a[w]]], np.nan)
F = np.load(H / "fee.npy", mmap_mode="r")
for h in hs: u[f"r{h}"] = X[h]; u[f"g{h}"] = G[h]
u["st"] = st; kk, ii = u.k.values - 1, u.i.values
for n, A in dict(fee=F, sd=sd, mc=MC, dv=DV, p=Pf, m126=m126).items(): u[n] = A[kk, ii]
u["src"] = SRC[ii]; u["last"] = LAST[ii]
u["cost"] = np.select([u.dv >= 50e6, u.dv >= 20e6, u.dv >= 5e6, u.dv >= 2e6], [.0005, .0008, .0015, .0025], np.where(u.mc >= 2e9, .0010, .0020))
u.to_parquet(H / "meas.parquet"); print(u.describe().round(3).to_string()[:3000])
