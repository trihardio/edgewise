"""Among the worst 5% of filers, which price state falls most? Terciles, 63-session return of a short net of nothing, minus IWM."""
from pbook import *
g = pd.read_parquet(W / "grid.parquet"); FE = feemat(); g["fee"] = FE[g.t.values, g.j.values]; g["s"] = np.load(W / "s_cat_1.npy"); g["q"] = g.groupby("t").s.rank(pct=True); g["to"] = g.dv / g.mc; iw = np.expm1(CI[np.minimum(g.t.values + 64, T)] - CI[g.t.values + 1]); g["x"] = g.s63.clip(-1, 3) - iw; g["dead"] = SRC[g.j.values] == 0
for lab, U in (("worst 5%", g[g.q <= .05]), ("everyone", g[g.s.notna()])):
    print(lab, "n", len(U), "mean %.2f" % (100 * U.x.mean()), "| SEC-priced only %.2f" % (100 * U.x[U.dead].mean()), "Yahoo %.2f" % (100 * U.x[~U.dead].mean()))
    for c in ("mc", "p", "m5", "m21", "m126", "m252", "sd", "to", "fee"):
        k = U.groupby("t")[c].rank(pct=True); o = []
        for a, b in ((0, .2), (.2, .4), (.4, .6), (.6, .8), (.8, 1.01)): q = U[(k > a) & (k <= b)]; d = q.groupby("t").x.mean(); o.append("%6.2f(%4.1f)" % (100 * d.mean(), d.mean() / d.std() * np.sqrt(len(d) / 3)))
        print(f"  {c:5s} low to high", " ".join(o))
