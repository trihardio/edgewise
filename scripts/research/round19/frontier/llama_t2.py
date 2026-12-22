import sys, numpy as np, pandas as pd
from llama_test import *
sh = lambda r: r.mean() / r.std() * 365 ** .5
def show(k, s, q=.3, H=7, uu=u):
    s = s.where(uu).replace([np.inf, -np.inf], np.nan); r = book(hold(fifths(P, s, q), H)); r = r[r.index >= "2022-01-01"]; g = r.groupby(r.index.year)
    print(f"{k:22s} n{s.notna().sum(axis=1)['2024':].mean():4.0f} sh {sh(r):5.2f} ann {r.mean() * 365:6.1%} |", " ".join(f"{sh(x):5.2f}" for _, x in g)); return r
if __name__ == "__main__":
    for k in ("fees", "rev"):
        x = L[k].where(L[k].rolling(30, min_periods=20).mean() > 300)
        for a, b in ((30, 180), (30, 365), (14, 120), (60, 365)):
            pr = -(lc.rolling(a).mean() - lc.rolling(b, min_periods=30).mean()); v = gr(x, a, b) + pr; m = v.notna()
            for H in (7, 30): show(f"{k}_val{a}_{b}_H{H}", v, H=H)
            show(f"  price only {a}_{b}", pr.where(m)); show(f"  rank sum", gr(x, a, b).where(u).rank(axis=1, pct=True) + pr.where(m & u).rank(axis=1, pct=True))
