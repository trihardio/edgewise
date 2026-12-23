"""Own reduced panel from round 19's survivor-free arrays: only names that were ever eligible -> data/p.npz (float32, T x n)"""
import numpy as np, pandas as pd
from pathlib import Path
U = Path(__file__).parents[2] / "round19/us_factory/data"; H = Path(__file__).parent / "data"
m = np.load(U / "meta.npz"); LAST, SRC, END = m["LAST"], m["SRC"], m["END"]
L = lambda k: np.load(U / f"{k}.npy", mmap_mode="r")
MC, Pf, DV20, R, P, O = (L(k) for k in ("MC", "Pf", "DV20", "R", "P", "O")); T, N = R.shape
keep = []
for a in range(0, N, 800):
    s = slice(a, min(a + 800, N)); mc, p, d = (np.asarray(x[:, s]) for x in (MC, Pf, DV20))
    e = (mc >= 3e8) & (p >= 3) & ((d >= 2e6) | (SRC[s][None] == 0)); keep += list(a + np.flatnonzero(e.sum(0) > 0))
J = np.array(keep); print("kept", len(J), "yahoo", SRC[J].mean())
g = lambda x: np.concatenate([np.asarray(x[:, J[i:i + 800]]) for i in range(0, len(J), 800)], 1).astype("f4")
r = g(R); out = dict(J=J, days=m["days"], ciks=m["ciks"][J], LAST=LAST[J], SRC=SRC[J], END=END[J], YS=m["YS"][J], R=r)
nz = pd.DataFrame(np.where(r != 0, r, np.nan)); out["sd"] = nz.rolling(60, min_periods=20).std().values.astype("f4"); del nz
lc = np.cumsum(np.log1p(np.clip(r, -.95, 5)), 0).astype("f4"); m126 = np.full_like(lc, np.nan); m126[126:] = lc[126:] - lc[:-126]; out["m126"] = m126
for k, x in dict(MC=MC, Pf=Pf, DV=DV20, O=O, P=P).items(): out[k] = g(x)
out["first"] = np.array([np.flatnonzero(np.isfinite(out["P"][:, i]))[0] for i in range(len(J))])
np.savez(H / "p.npz", **out); print({k: v.shape for k, v in out.items()})
yr = out["days"].astype("datetime64[Y]").astype(int) + 1970
E_ = (out["MC"] >= 3e8) & (out["Pf"] >= 3) & ((out["DV"] >= 2e6) | (out["SRC"][None] == 0))
for y in range(2010, 2027): print(y, int(E_[yr == y].sum(1).mean()), "sec-priced", int(E_[yr == y][:, out["SRC"] == 0].sum(1).mean()), end=" | ")
