"""Pump Echo without a choice of setting: bets, win rate, and the chance of its profit if every quote were fair (one draw a day and product)."""
from gas5 import *
import gas_book as G
US = load("KXAAAGASD"); C = G.candidates(US, {"KXAAAGASD": US, "KXDIESELD": load("KXDIESELD")}); T = pd.concat([G.run(v[v.d >= "2026-07-01"])[1].assign(cfg=str(k)) for k, v in C.items()]); T = T[T.n > 0]; T["n"] /= 10; T["pl"] /= 10
c, u = pd.factorize(T.d.astype(str) + T.s); rng = np.random.default_rng(9); N = []
for _ in range(4000): y = rng.random(len(u))[c] < T.mid.to_numpy(); N.append(((np.where((T.side == "yes").to_numpy(), y, ~y) - T.c.to_numpy()) * T.n.to_numpy()).sum())
N = np.array(N); g = T.groupby("d").pl.sum(); R = (T.pay - T.c) / T.c; q = T.drop_duplicates(["t"]); print("bets over ten settings", len(T), "contracts lines", len(q), "days", T.d.nunique(), "win", round(100 * T.pay.mean(), 1), "avg R", round(R.mean(), 3), "money-weighted", round(T.pl.sum() / (T.n * T.c).sum(), 3), "profit", round(T.pl.sum()), "fair quotes mean", round(N.mean()), "95%", round(np.quantile(N, .95)), "chance", (N >= T.pl.sum()).mean(), "day t", round(g.mean() / g.std() * len(g) ** .5, 2), "best 5 days share", round(g.nlargest(5).sum() / g.sum(), 2))
print("by product", {s: (round(x.pl.sum()), round(100 * (x.pay - x.c).mean(), 1)) for s, x in T.groupby("s")}, "by side", {s: (round(x.pl.sum()), round(100 * (x.pay - x.c).mean(), 1)) for s, x in T.groupby("side")})
