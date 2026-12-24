"""The yearly choice again with my flags and only the lists that need no other data (borrow and unlock), over the three claimed books: does it pick the same, and does it matter? Plus: borrow pages kept only when their reason (negative funding) was already visible."""
import sys, os
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; RS = H.parents[1]; sys.path.insert(0, str(H.parent / "vetoes")); sys.dont_write_bytecode = True
import coin_books as LB
from c1_util import *
K = pd.read_pickle(H / "data/flags.pkl"); B = K["B"]
Z = np.load(RS / "round20/review_insider_crypto/data/panel.npz", allow_pickle=True); g = pd.DatetimeIndex(Z["grid"]); F = pd.DataFrame(np.nan_to_num(Z["F"]), g).groupby(g.floor("D")).sum(); F.columns = [str(c) for c in Z["coins"]]
m = np.maximum(F.rolling(14, min_periods=11).mean(), F.rolling(3).mean()).shift(1).reindex(index=B.index, columns=B.columns)
pt = pd.Series([pd.Timestamp("2024-06-01") + pd.Timedelta(days=8 * (int((d - pd.Timestamp("2024-06-01")).days // 8) + 1)) for d in B.index], B.index)   # end of the page a day lies in
seen = pd.DataFrame(False, B.index, B.columns)
for i, d in enumerate(B.index):                              # a page was fetched when any day of its 8 days had funding under -0.05% a day; keep it for day d only if one such day was not after d
    s = pt.iloc[i] - pd.Timedelta(days=8); seen.iloc[i] = (m.loc[s:d] < -5e-4).any().to_numpy() if s >= B.index[0] else False
Bk = B.where(seen); print("over 100% days", int((B > 1).sum().sum()), "of them with the reason already visible", int((Bk > 1).sum().sum()), flush=True)
R = {}
for b in ("lean", "flow", "picker"):
    D, names, W, lag, f = LB.BOOKS[b](); D = pd.DatetimeIndex(D); bn = [bare(str(n).split(":")[-1]) for n in names]
    def put(X):
        Y = X.reindex(D - pd.Timedelta(days=lag)); o = {}
        for c in X.columns: o.setdefault(bare(c), Y[c].fillna(False).astype(bool).to_numpy())
        z = np.zeros(len(D), bool); return np.column_stack([o.get(n, z) for n in bn])
    bo = lambda th, Q=B: put(Q.gt(th).astype(float).rolling(3, min_periods=1).max() > 0); un = lambda h, th: put((K[f"A{h}"] > th) & K["known"])
    L = {"b100+u5/30": bo(1.) | un(30, .05), "b50+u3/30": bo(.5) | un(30, .03), "b200+u10/30": bo(2.) | un(30, .10), "b100+u10/60": bo(1.) | un(60, .10), "fixed, reason seen": bo(1., Bk) | un(30, .05)}
    r = {"base": f(W)} | {n: f(veto(W, X)) for n, X in L.items()}; R[b] = pd.DataFrame(r); os.chdir(H); print(b, {n: st(v["2024-01-01":])["cagr"] for n, v in r.items()}, flush=True)
menu = ["b100+u5/30", "b50+u3/30", "b200+u10/30", "b100+u10/60"]; G = pd.concat([R[b][menu].sub(R[b].base, axis=0) for b in R]).groupby(level=0).mean(); ch = {}
for y in (2024, 2025, 2026): p = G[G.index.year < y]; ch[y] = (p.mean() / p.std() * len(p) ** .5).round(2).to_dict()
print("t before each January", ch); pk = {y: max(v, key=v.get) for y, v in ch.items()}; print("my choice", pk)
for b in R: v = pd.concat([R[b].loc[R[b].index.year == y, pk[y]] for y in pk]); d = v - R[b].base["2024-01-01":]; print(b, "chain with my choice", st(v), "t", tt(d))
