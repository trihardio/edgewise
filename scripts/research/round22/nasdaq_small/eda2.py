from lib22 import *
e = pd.read_parquet(W / "ern_tab.parquet"); print(len(e), "Yahoo open", e.io.mean().round(2), e.y.value_counts().sort_index().to_dict())
t = e[(e.p0 >= 2) & (e.mc >= 5e7)]
for b, lo, hi in (("50-150m", 5e7, 1.5e8), ("150-300m", 1.5e8, 3e8), ("300m-1bn", 3e8, 1e9)):
    for a, z in ((-2, -.1), (-.1, -.03), (-.03, .03), (.03, .06), (.06, .1), (.1, .2), (.2, 3)):
        u = t[(t.mc >= lo) & (t.mc < hi) & (t.day0 >= a) & (t.day0 < z)]; print(f"{b:9s} day0 {a:5.2f} to {z:4.2f} n{len(u):6d}", " ".join("%d:%.1f(%.1f)" % (h, 100 * cm(u[f"x{h}"], u.k)[0], cm(u[f"x{h}"], u.k)[1]) for h in (5, 21, 63)), "| 63 to18 %.1f 19on %.1f med %.1f" % (100 * u.x63[u.y <= 2018].clip(-1, 3).mean(), 100 * u.x63[u.y > 2018].clip(-1, 3).mean(), 100 * u.x63.median()))
u = t[(t.mc < 3e8) & (t.day0 > .06)]; print("50-300m jump>6% by year x63", (100 * u.groupby("y").x63.apply(lambda x: x.clip(-1, 3).mean())).round(1).to_dict(), u.groupby("y").size().to_dict()); print("Yahoo only", cm(u.x63[u.io], u.k[u.io]), "dead/SEC", cm(u.x63[~u.io], u.k[~u.io]))
