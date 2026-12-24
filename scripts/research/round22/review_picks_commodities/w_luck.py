"""Luck: the whole procedure (yearly choice included) on wrong signals. 12 draws dealt to the wrong commodity, 12 draws 1 to 10 years late."""
import numpy as np, pandas as pd
from w_mix import *; from sim import *
D = pd.read_pickle(H / "data/w_mix_base.pkl"); r, V = D["r"], D["V"]; c, ro = era(r.index); rg = np.random.default_rng(7); real = D["y"]
for kind in ("wrong commodity", "late"):
    o = []
    for i in range(12):
        p = dict(zip(N, rg.permutation(N))); s = int(rg.integers(252, 2520)); Z = {a: {k: (f.rename(columns=p)[N].where(r.notna()) if kind[0] == "w" else f.shift(s)) for k, f in v.items()} for a, v in V.items()}
        o.append(sharpe(mix(Z, r, c, ro)[0]["2000":])); print(kind, i, round(o[-1], 2), flush=True)
    print(kind, "mean", round(np.nanmean(o), 2), "best", round(np.nanmax(o), 2), "real from 2000", round(sharpe(real["2000":]), 2), flush=True)
