"""Leverage and chance of losing half on my own series; loss months shared with BTC trend."""
from core import *
a0 = ybounds(2020)[0]; a22 = ybounds(2022)[0] - a0; q = np.load(H / "data/core.npz"); WR = np.load(H / "data/chain.npz")["WW"].astype(float); rng = np.random.default_rng(5)
def halve(v, n=4000, blk=20): v = np.log1p(np.maximum(v, -.99)); st = rng.integers(0, len(v) - blk, (n, 1095 // blk + 1)); p = v[(st[..., None] + np.arange(blk)).reshape(n, -1)[:, :1095]].cumsum(1); return round(100 * (p.min(1) < np.log(.5)).mean())
for nm, Wc in (("rotation", q["W"] * 0), ("joint", q["W"])):
    for m in (1, 2): r = joint(WR, Wc, cap=m, mult=m, fin=.10)[0][a0:]; s = stats(r, dates[a0:]); print(nm, m, "x", s["cagr"], s["sh"], s["dd"], "halving 3y %", halve(r), "2022 on", halve(r[a22:]))
c = pd.Series(np.load(H / "data/chain.npz")["r"], dates[a0:]).resample("ME").sum().corr(pd.Series(q["c"], dates[a0:]).resample("ME").sum()); print("sleeve monthly corr", round(c, 2))
