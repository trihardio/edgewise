"""Size of the LOO day book: money by expected move, by dispersion of the morning, and constant swing. Each compared at equal swings through its Sharpe. Versions fixed M10 g10."""
import numpy as np, pandas as pd
import loo as L
from book2 import sr, line
a = L.a; U = {"Nasdaq $50m+": a[a.nq], "all US $50m+": a}
for nm, u in U.items():
    z, use, s, l = L.book(u, 10, 10, full=True); days = z.index; print("\n==", nm); line(z, "equal money")
    v = pd.concat([s.assign(w=(-s.ex).clip(upper=120), r=-s.oc), l.assign(w=l.ex.clip(upper=120), r=l.oc)]); q = v.w.mean(); x = (v.w / q * (v.r - .001)).groupby(v.d).sum().reindex(days).fillna(0) / 20; line(x, "money by expected move"); g = (v.w / q).groupby(v.d).sum().reindex(days).fillna(0) / 20; print("     gross mean", round(g.mean(), 2), "max", round(g.max(), 2))
    e = pd.concat([s.ex.abs().groupby(s.d).sum(), l.ex.abs().groupby(l.d).sum()], axis=1).fillna(0).sum(axis=1).reindex(days).fillna(0); t = pd.qcut(e.rank(method="first"), 5, labels=False); print("     day sorted by total expected move, bps:", (z.groupby(t).mean() * 1e4).round(1).tolist(), "Sharpe", z.groupby(t).apply(sr).round(2).tolist())
    vol = z.rolling(60).std().shift(1); w = (z.std() / vol).clip(.3, 2).fillna(1); line(z * w, "constant swing (60 days)")
    m = u.drop_duplicates("d").set_index("d"); sg = m.sgap.reindex(days); print("     by SPY gap fifth, bps", (z.groupby(pd.qcut(sg, 5, labels=False)).mean() * 1e4).round(1).tolist(), "| by weekday", (z.groupby(days.dayofweek).mean() * 1e4).round(1).tolist())
    ear = pd.concat([s, l]); print("     results overnight: share", round(ear.er.mean(), 2), "bps", round(ear.assign(r=np.r_[-s.oc, l.oc]).groupby("er").r.mean().mul(1e4).round(1).to_dict()[True], 1), "others", round(ear.assign(r=np.r_[-s.oc, l.oc]).groupby("er").r.mean().mul(1e4).to_dict()[False], 1))
