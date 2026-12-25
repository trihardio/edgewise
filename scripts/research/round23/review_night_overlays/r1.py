"""Blind step 1: the overlay's own book on the event table, with the ranking of the round 22 reviewer and with my own."""
from mine import *
t = pd.read_parquet(W / "t6.parquet"); F0 = ["jump", "z", "r5", "r21", "r63", "r126", "r252", "lsd", "lcap", "lp", "hi52", "to", "vs"]
print("events", len(t), "by year (all / dead)", {int(y): (len(g), int((g.kind == "sec").sum())) for y, g in t.groupby("y")}); print("sorted by k", t.k.is_monotonic_increasing, "entry minus event session", t.e1.sub(t.k).value_counts().head(4).to_dict())
t["mysc"] = myrank(t, F0); d = arr(t); o = {}
for nm, sc in (("given", t.sc.to_numpy()), ("mine", t.mysc.to_numpy())):
    for c, au, tag in ((1., .25, "careful"), (2., .25, "careful 2x"), (1., None, "table")):
        q = [standalone(d, sel(t, sc, v), sc, v[3], v[4], c, au) for v in GRID]; P, I = np.array([x[0] for x in q]), np.array([x[1] for x in q]); ch = choose(P); r, iv = np.zeros(T), np.zeros(T)
        for y, u in ch.items(): m = yr == y; r[m], iv[m] = P[u][:, m].mean(0), I[u][:, m].mean(0)
        h = r + np.r_[0, iv[:-1]] / 2 * (TWM - TB); x = h[A16:ZZ]; print(f"{nm:6s} {tag:11s} plain", st(r[A16:ZZ]), "hedged TWM", st(x), "over bills %.1f%%" % (252e2 * (x - TB[A16:ZZ]).mean()), "|", yrs(x), "| invested %.2f max %.2f" % (iv[A16:ZZ].mean(), iv.max()), flush=True)
        o[f"P_{nm}_{tag.replace(' ', '')}"] = P.astype("f4")
        if nm == "given" and tag == "careful": print("   versions chosen", {y: [GRID[i] for i in u][:2] for y, u in list(ch.items())[::5]})
np.savez(ME / "data/r1.npz", mysc=t.mysc.to_numpy(), **o)
