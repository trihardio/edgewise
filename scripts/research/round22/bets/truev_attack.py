"""Attacks on the April to July result: what stood in the book, what traded, and what a wrong copper path earns. truev_attack.py"""
from truev_old import *
q = panel(); f = honest(vo); j = chance(q, f); J = j[j.k.between(1, 23)]; b = bets(J, .05, p="P"); b["sp"] = b.ask - b.bid
print("hour of the bet", b.k.value_counts().sort_index().to_dict()); line("by spread", b.assign(s=pd.cut(b.sp, [0, .03, .06, .1, .2, .5, 1])), "s"); line("by cost", b.assign(co=pd.cut(b.cost, [0, .2, .4, .6, .8, .9, 1])), "co"); line("by |chance - middle|", b.assign(e=pd.cut((b.P - b.mid).abs(), [0, .1, .2, .3, .5, 1])), "e")
print("quote rows a market", round(len(q) / q.t.nunique(), 1), "| spread at hour 1, 2, 3, 6, 12:", [round(100 * (q.ask - q.bid)[(q.k == h) & (q.bid > 0) & (q.ask < 1)].median()) for h in (1, 2, 3, 6, 12)])
one = b.sort_values("d").groupby("d").first(); print("days", b.d.nunique(), "| day means c", (100 * b.groupby("d").pl.mean()).round().astype(int).tolist())
T = pd.read_parquet(D / "data/truev_old_trades.parquet").merge(O[["t", "d", "f", "r"]], on="t"); T["yes"] = (T.r == "yes") * 1.; T["tau"] = ((T.time - T.d).dt.total_seconds() // 3600).astype(int); z = chance(T, f); y = z.side == "yes"; z["cost"] = np.where(y, z.price, 1 - z.price); z["cost"] += fee(z.cost); z["pl"] = np.where(y, z.yes, 1 - z.yes) - z.cost; z["edge"] = np.where(y, z.P, 1 - z.P) - z.cost; print("trades", len(z), "contracts a day", round(z.n.sum() / z.d.nunique()), "median size", z.n.median())
for a, e in ((-1, -.05), (-.05, .05), (.05, .15), (.15, 1), (.05, 1)):
    w = z[(z.edge > a) & (z.edge <= e) & z.tau.between(1, 23)]; m = w.groupby("d").pl.mean(); print(f"takers with copper's edge {a} to {e}: trades {len(w)} days {len(m)} contracts {w.n.sum():.0f} per trade {100 * w.pl.mean():+.1f}c, per contract {100 * (w.pl * w.n).sum() / w.n.sum():+.1f}c, day t {m.mean() / m.std() * len(m) ** .5:+.1f}, dollars {(w.pl * w.n).sum():+.0f}, at most 25 contracts each {(w.pl * w.n.clip(upper=25)).sum():+.0f}")
s = []
for r in b.itertuples(): u = T[(T.t == r.t) & (T.time > r.d + pd.Timedelta(hours=r.k)) & (T.time <= r.d + pd.Timedelta(hours=r.k + 2))]; pr = r.ask if r.side > 0 else 1 - r.bid; own = u.side.eq("yes" if r.side > 0 else "no"); s.append(u.n[own & (np.where(u.side.eq("yes"), u.price, 1 - u.price) <= pr + .005)].sum())
b["avail"] = s; line("bets where somebody traded there within 2 hours", b[b.avail > 0]); print("median contracts then", b.avail[b.avail > 0].median())
rng = np.random.default_rng(5); G = [100 * bets(chance(q, fair8(vo, rng=rng)).query("k >= 1 and k <= 23"), .05, p="P").pl.mean() for _ in range(60)]; print("copper paths of other days, 60 draws: mean", np.mean(G).round(1), "best", np.max(G).round(1), "real", round(100 * b.pl.mean(), 1))
import truev3 as t3; keep = t3.copper; h0, l0 = keep()
for lag in (1, 3, 6): t3.copper = lambda cols=None, L=lag: (h0.shift(L), l0); line(f"copper {lag} h old", bets(chance(q, fair8(vo)).query("k >= 1 and k <= 23"), .05, p="P"))
t3.copper = lambda cols=None: (h0 * 0 + 1e-7 * rng.normal(size=h0.shape), l0); g = fair8(vo); line("no copper at all (last value only)", bets(chance(q, g).query("k >= 1 and k <= 23"), .05, p="P"))
