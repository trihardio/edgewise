"""What was really traded on TruEV: the same side as a taker, at his price and size, when copper's chance agreed."""
from truevlib import *
x = markets(); f = fair(index(x)); q = pd.read_parquet(D / "data/trades_KXTRUEV.parquet").merge(x[["t", "d", "f", "yes"]], on="t"); q["tau"] = ((q.time - q.d).dt.total_seconds() // 3600).astype(int); z = chance(q, f); z["day"] = z.d; y = z.side == "yes"; z["cost"] = np.where(y, z.price, 1 - z.price); z["cost"] += fee(z.cost); z["Ps"] = np.where(y, z.P, 1 - z.P); z["pl"] = np.where(y, z.yes, 1 - z.yes) - z.cost; z["edge"] = z.Ps - z.cost; z["mo"] = z.d.dt.strftime("%m")
print("trades", len(z), "days", z.d.nunique(), "contracts a day", round(z.n.sum() / z.d.nunique()), "dollars a day", round((z.n * z.cost).sum() / z.d.nunique()), "median size", z.n.median()); print("contracts by hour", z.groupby("tau").n.sum().round().astype(int).to_dict())
def show(n, b, by=None):
    if len(b) < 10: return print(n, len(b))
    g = (b.pl * b.n).groupby(b.d).sum(); m = b.pl.groupby(b.d).mean(); print(f"{n:34s} trades {len(b):5d} days {len(g):3d} contracts {b.n.sum():7.0f} per trade {100 * b.pl.mean():+.1f}c per contract {100 * (b.pl * b.n).sum() / b.n.sum():+.1f}c day t {m.mean() / m.std() * len(m) ** .5:+.1f} | $ {g.sum():+.0f} on {(b.cost * b.n).sum():.0f}, a day {g.mean():+.1f}, green {100 * (g > 0).mean():.0f}%" + (" | " + " ".join(f"{k}:{100 * r.pl.mean():+.0f}c/${(r.pl * r.n).sum():+.0f}" for k, r in b.groupby(by)) if by else ""))
show("all takers", z)
for a, b in ((-1, 0), (0, .05), (.05, .1), (.1, .2), (.2, 1), (-1, -.05), (-1, -.15)): show(f"copper's edge {a} to {b}", z[(z.edge > a) & (z.edge <= b)])
for a, b in ((0, 6), (7, 12), (13, 18), (19, 23), (24, 29)): show(f"edge > 5c, hours {a}-{b}", z[(z.edge > .05) & z.tau.between(a, b)])
show("edge > 5c by month", z[z.edge > .05], "mo"); c = z[z.edge > .05].assign(n=lambda t: t.n.clip(upper=100)); show("edge > 5c, 100 contracts at most", c, "mo")
