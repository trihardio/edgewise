"""Metals, energy, S&P: quotes follow the last minutes too slowly? Weekly refit forward, pooled. (The slope on r5 was seen on all weeks before this was written.)"""
from lib import *
j = pd.read_parquet(D / "data/metals.parquet"); j["mid"] = (j.bid + j.ask) / 2; j["day"] = j.c.dt.date; j["sp"] = j.ask - j.bid; j["lm"] = lg(j.mid); j["tk"] = (j.k - 7) / 4; j["lm_k"] = j.lm * j.tk; j["w"] = j.c.dt.to_period("W-SUN").dt.start_time; u = 4 * j.mid * (1 - j.mid)
def slope(z, v):
    w = z.mid * (1 - z.mid); g = pd.DataFrame({"n": (z.yes - z.mid) * z[v], "d": w * z[v] ** 2}).groupby(z.day).sum(); b = g.n.sum() / g.d.sum(); e = g.n - b * g.d; return "%+.3f (%+.1f)" % (b, b * g.d.sum() / np.sqrt((e ** 2).sum()))
j["rest"] = j.z0 - j.r1  # placeholder of the older part of the move
print(pd.DataFrame({n: {v: slope(z, v) for v in ("r1", "r3", "r5", "z0", "i1")} for n, z in [("all", j)] + list(j.groupby("coin")) + [(f"k{a}", j[j.k == a]) for a in (3, 5, 7, 9, 11)]}).T.to_string())
for c in ("r1", "r3", "r5", "z0"): j["w" + c] = j[c] * u
W = sorted(j.w.unique()); base = ["lm", "lm_k"]
for n, C in {"r5": base + ["wr5"], "r1 r3 r5 z0": base + ["wr1", "wr3", "wr5", "wz0"], "z0": base + ["wz0"]}.items():
    X = pd.Series(np.nan, j.index)
    for w in W[1:]: tr = j[j.w < w]; te = j.index[j.w == w]; b = logit.fit(tr[C], tr.yes, 20.); X[te] = logit.prob(b, j.loc[te, C])
    z = j.assign(X=X).dropna(subset=["X"]); z["mo"] = np.where(z.c < "2026-12-01", "Nov", "Dec"); d = (loss(z.mid, z.yes) - loss(z.X, z.yes)).groupby(z.day).mean() * 1e4; print(f"== {n} gain {d.mean():+.1f}e-4 day t {d.mean() / d.std() * len(d) ** .5:+.1f}", dict(zip(C, np.round(b, 2).tolist())))
    for ed in (.01, .02, .03): b = bets(z, ed); line(f"edge {ed}", b, "mo")
    line("edge 0.02 by market", bets(z, .02), "coin"); line("edge 0.02 a minute later", bets(z, .02, late=True), "mo")
