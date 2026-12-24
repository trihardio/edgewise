"""Jump drift under $300m and the raise events, split by the walk-forward filing score (does the do-not-hold score clean them?)"""
from book22 import *
e = pd.read_parquet(W / "k8_tab.parquet"); z = np.load(W / f"ml_{sys.argv[1]}.npz"); e["hs"] = z["hs"]; e["r"] = z["all_mix"]; e["q"] = z["ern_mix"]; e = e[(e.p0 >= 2) & (e.hs < .015) & (e.y >= 2015)]
def row(nm, u, c="x"): print(f"{nm[:44]:44s} n{len(u):5d}", " ".join("%d:%.1f(%.1f)" % (h, 100 * cm(u[f"{c}{h}"], u.k)[0], cm(u[f"{c}{h}"], u.k)[1]) for h in (5, 21, 42, 63)), "med63 %.1f win %.0f" % (100 * u[f"{c}63"].median(), 100 * (u[f"{c}63"] > 0).mean()))
J = e[(e["i2.02"] == 1) & (e.day0 > .06) & (e.mc < 1.5e8)]; row("jump>6%, 40-150m", J)
for a, b in ((0, .3), (.3, .6), (.6, .8), (.8, .9), (.9, 1.01)): row(f"  filing rank {a}-{b}", J[(J.r >= a) & (J.r < b)])
for n, u in (("  no offering form in 126", (J["m126"] * 0 == 0) & True), ("  day0 6-10%", J.day0 < .1), ("  10-20%", J.day0.between(.1, .2)), ("  >20%", J.day0 > .2), ("  volume spike > 3", J.vs > 3), ("  volume spike < 3", J.vs < 3), ("  m126<-20%", J.m126 < -.2), ("  m126>20%", J.m126 > .2), ("  near high", J.hi52 > -.05), ("  hs < .7%", J.hs < .007), ("  Yahoo", J.io), ("  dead", ~J.io)): row(n, J[u])
Q = e[(e.day0 > .06) & (e["i2.02"] == 0) & (e.mc < 1.5e8)]; row("jump>6% on another 8-K, 40-150m", Q)
for i in ("1.01", "8.01", "7.01", "5.02", "2.01"): row(f"  item {i}", Q[Q["i" + i] == 1])
Q = e[(e.day0 < -.1) & (e.mc < 1.5e8)]; row("fall>10% on any 8-K, 40-150m", Q, "z")
print("by year jump x42", {int(y): (round(100 * float(v.x42.clip(-1, 3).mean()), 1), len(v)) for y, v in J.groupby("y")})
