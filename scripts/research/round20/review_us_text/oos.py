"""Did the types chosen each January go on losing money the next year? Event level, no sizing."""
from book import *
def tw(x, k): x = np.asarray(x); mu = x.mean(); s = pd.Series(x - mu).groupby(np.asarray(k) // 5).sum(); return round(100 * mu, 2), round(mu / (np.sqrt((s ** 2).sum()) / len(x)), 2), len(x)
p = pd.read_parquet(HH / "lab_ev.parquet"); p = p[(p.y >= 2015)].drop_duplicates(["j", "k"]).dropna(subset=["net"]); print("lab picks, net of cost and fee, v matched:", tw(p.net, p.k), "median", round(100 * p.net.median(), 2)); print({y: tw(g.net, g.k)[:2] for y, g in p.groupby("y")})
g = -p.x63 - p.f2 * .25; ok = g.notna(); print("same v IWM:", tw(g[ok].clip(-3, 1), p.k[ok]))
m = pd.read_parquet(HH / "meas2.parquet"); e = pd.read_parquet(HH / "ev.parquet"); e = e[(e.since > 21) & ~e.ty.str.startswith("x")]
for fee in ("mine", "lab"):
    m["fee"] = m["fee_" + fee]; E = e.merge(m[(m.fee < 3) & (m.st >= 0)], on=["i", "k"]); pick, _ = choose(E); E["y"] = yr[E.k]
    for b in ((2.5, .02), (2, .03)):
        S = pd.concat([E[(E.y == y) & E.ty.isin(pick[(b, y)])] for y in range(2015, 2027)]).drop_duplicates(["i", "k"]); n = -(S.r63 - S.g63) - S.fee / 400 - 2 * S.cost; w = n.notna(); print("my picks, fee", fee, b, tw(n[w], S.k[w]), "median", round(100 * n.median(), 2), {y: tw(n[w & (S.y == y)], S.k[w & (S.y == y)])[0] for y in range(2015, 2027) if (w & (S.y == y)).sum() > 1})
