"""Taker and resting-order results of idea B. testB.py nov|dec"""
from lib import *
nov = sys.argv[1] == "nov"; j = pd.read_parquet(D / "data/predB.parquet"); j = j[(j.c < "2026-12-01") == nov]; print(j.c.min(), j.c.max(), len(j), j.t.nunique())
T = j.groupby("k").apply(lambda g: pd.Series({"mid": loss(g.mid, g.yes).mean(), **{n: (loss(g.mid, g.yes) - loss(g["X" + n], g.yes)).mean() * 1e4 for n in ("q", "own", "all")}, "t_all": (lambda d: d.mean() / d.std() * len(d) ** .5)((loss(g.mid, g.yes) - loss(g.Xall, g.yes)).groupby(g.c.dt.date).mean())})); print("log loss of the quote; gain over it in 1e-4\n", T.round(3).T.to_string())
for a, b in ((1, 2), (3, 4), (5, 7), (8, 10), (11, 13)):
    z = j[j.k.between(a, b)]
    for n in ("own", "all"):
        for ed in (.01, .02, .04): line(f"taker {n} k {a}-{b} edge {ed}", bets(z, ed, p="X" + n))
        line(f"   a minute later, edge 0.02", bets(z, .02, late=True, p="X" + n))
def rest(z, m, p):
    """Join the bid (or the ask for NO) for one minute; filled only when a trade goes through the price."""
    y = z[(z[p] - z.bid > m) & (z.lo1 < z.bid - 1e-6)].assign(side=1); n = z[(z.ask - z[p] > m) & (z.hi1 > z.ask + 1e-6)].assign(side=-1); b = pd.concat([y, n]); b["cost"] = np.where(b.side > 0, b.bid, 1 - b.ask); b["pl"] = np.where(b.side > 0, b.yes, 1 - b.yes) - b.cost; return b
for a, b in ((1, 4), (5, 7), (8, 10), (11, 13)):
    z = j[j.k.between(a, b)]; line(f"resting, both sides always, k {a}-{b}", rest(z, -9, "Xall"))
    for m in (.01, .02, .04): line(f"resting all k {a}-{b} margin {m}", rest(z, m, "Xall"))
