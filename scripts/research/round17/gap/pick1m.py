"""Coin-days with the order-book premium past 1% inside an hour (liquid coins, design). A random sample of each side, plus a random sample of all."""
import numpy as np
import pandas as pd
from common import H, Panel, roll_med_daily

P = Panel("design", "pc sc pq sq prh")
lo = np.load(H / "cache/plow_design.npz")["lo"]
liq = (np.nan_to_num(roll_med_daily(P.pq)) >= 5e6) & (np.nan_to_num(roll_med_daily(P.sq)) >= 1e6) & np.isfinite(P.pc / P.sc)
D = P.idx[::24]
f = lambda m: (m & liq).reshape(-1, 24, m.shape[1]).any(1)  # noqa: E731
rng = np.random.default_rng(17)
L = []
for k, m in (("hi", f(P.prh > .01)), ("lo", f(lo < -.01))):
    t, j = np.nonzero(m)
    s = rng.choice(len(t), 450, replace=False)
    L.append(pd.DataFrame(dict(sym=P.syms[j[s]], day=D[t[s]].strftime("%Y-%m-%d"), kind=k)))
pd.concat(L).to_csv(H / "sample1m.csv", index=False)
