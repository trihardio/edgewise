"""Is it the raise or just a good jump? Earnings-release 8-Ks (2.02) of small companies by opening jump, with and without a raise phrase"""
from ph import *
g = hits("guideup+guideup2+gup3")[["an"]].assign(up=1); q = K8[K8["items"].fillna("").str.contains("2.02", regex=False) & (K8.k > 25) & (K8.k < T)].merge(g, on="an", how="left"); q["up"] = q.groupby(["j", "k"]).up.transform("max").fillna(0)
m = np.concatenate([np.array(MC[:, j])[v.k.values - 1] for j, v in q.sort_values("j").groupby("j")]); q = q.sort_values("j"); q["m0"] = m; q = q[(q.m0 >= 5e7) & (q.m0 < 1e9)].drop_duplicates(["j", "k"]); e = features(q[["j", "k", "up"]], (1, 21, 63)); e.to_parquet(W / "ern_small.parquet")
e = e[(e.p >= 2) & e.isopen]
for b, lo, hi in (("50-300m", 5e7, 3e8), ("300m-1bn", 3e8, 1e9)):
    for up in (0, 1):
        for a, z in ((-1, -.05), (-.05, 0), (0, .03), (.03, .08), (.08, .15), (.15, 2)):
            u = e[(e.mc >= lo) & (e.mc < hi) & (e.up == up) & (e.gap >= a) & (e.gap < z)]
            if len(u) >= 30: print(b, "raise" if up else "no   ", f"jump {a:5.2f} to {z:4.2f} n{len(u):6d}", " ".join("%d:%.1f(%.1f)" % (h, 100 * cm(u[f"g{h}"], u.k)[0], cm(u[f"g{h}"], u.k)[1]) for h in (1, 21, 63)))
