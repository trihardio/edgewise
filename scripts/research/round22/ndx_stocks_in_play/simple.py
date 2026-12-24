"""Does a rule a person can do by hand carry the edge? Gap fades without any model, same book, same costs. And what the model's picks look like."""
import numpy as np, pandas as pd
import book4 as B
from book2 import D, sr, dd, line
a = B.a.merge(pd.read_parquet(D / "panel.parquet", columns=["sym", "d", "prv", "io60", "on60", "hh", "k8", "r5", "pday"], filters=[("adv", ">=", 5e7)]), on=["sym", "d"]); a["ga"] = a.xg / a.atr; a["nf"] = a.k8 == 0
a["s1"] = -a.ga; a["s2"] = np.where(a.nf, -a.ga, 0); a["tug"] = a.io60 - a.on60; rk = lambda c: a.groupby("d")[c].rank(pct=True); a["s3"] = np.where(a.nf, rk("s1") + rk("tug"), 1.0); a["s4"] = a.s1.where(a.nf, 0) * (a.ga.abs() < 1.5); a["s5"] = np.where(a.nf, -a.xg, 0); a["s6"] = np.where(a.nf, rk("s1") + rk("tug") - (rk("r5") - .5) * .5, 1.0)
for nm, u in (("Nasdaq $50m+", a[a.nq]), ("all $50m+", a)):
    print("\n==", nm)
    for s, t in (("mix", "the model"), ("s1", "fade the largest gaps in ATR"), ("s2", "  without a filing"), ("s4", "  without a filing, gap under 1.5 ATR"), ("s5", "  largest gaps in %, no filing"), ("tug", "past 60 days: weak in the day, strong overnight"), ("s3", "gap fade + that habit, no filing"), ("s6", "  + 5-day run")):
        for k in (5, 20): line(B.book(u, s, k), f"{t[:22]} {k}+{k}")
s, l = B.legs(a[a.nq], "mix", 5); C = ["xg", "ga", "atr", "adv", "raw", "r5", "r20", "prv", "hh", "io60", "on60", "pday", "k8"]; print(pd.DataFrame({"short picks": s[C].median(), "long picks": l[C].median(), "everyone": a[a.nq][C].median()}).round(4).T.to_string()); print("no filing", s.nf.mean().round(2), l.nf.mean().round(2), "gap up among shorts", (s.xg > 0).mean().round(2), "gap down among longs", (l.xg < 0).mean().round(2))
