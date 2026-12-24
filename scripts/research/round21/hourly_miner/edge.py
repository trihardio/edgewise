"""The average move against the round trip, before any search: every fact on its own (rank, and rank of its 24h and 72h average), top fifth against bottom fifth, held 8/24/72 hours.
Prints gross made per 1.00 paid in cost, by period. Sign is taken from 2020-21, so 2022-26 is out of sample."""
from hm import *
P = Meta(); F, nm = [], []
for k, n in enumerate(P.names):
    for H in (8, 24, 72):
        for d in ((0,) if n in Grammar.LEVEL else (0, 24, 72)): F.append(([(0, k, 0)] + ([(O["MEAN"], d, 0)] if d else []) + [(O["RANK"], 0, 0)], 3, 0, H)); nm.append((n, d, H))
ys = [int(a) for a in sys.argv[1:]] or list(YEARS); g = {}; c = {}
for Y in ys:
    f = D / f"edge_{Y}.npz"
    if not f.exists(): a, b = Chunk(Y).score(F); np.savez(f, g=a.sum(1), c=b.sum(1), n=a.shape[1])
    z = np.load(f); g[Y], c[Y] = z["g"], z["c"]
g, c = pd.DataFrame(g, pd.MultiIndex.from_tuples(nm, names=["fact", "avg", "hold"])), pd.DataFrame(c, pd.MultiIndex.from_tuples(nm)); sg = np.sign(g[[y for y in ys if y < 2022]].sum(1)); late = [y for y in ys if y >= 2022]
c.index = g.index; t = pd.DataFrame({"early": g[[y for y in ys if y < 2022]].sum(1) * sg / c[[y for y in ys if y < 2022]].sum(1), "late": g[late].mul(sg, axis=0).sum(1) / c[late].sum(1), "late_net_yr%": (g[late].mul(sg, axis=0) - c[late]).mean(1) * 100, "yrs+": (g[late].mul(sg, axis=0) > c[late]).sum(1)}); t["sign"] = sg; t.to_csv(ME / "edge_facts.csv")
print("gross per 1.00 of cost, all facts, 2022-26: by hold", t.groupby("hold").late.describe()[["mean", "50%", "max"]].round(2).to_string()); print(t.sort_values("late", ascending=False).head(24).round(2).to_string())
