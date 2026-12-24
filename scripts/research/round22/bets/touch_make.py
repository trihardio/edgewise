"""Resting orders in the hourly high and low markets at the bar model's chance minus / plus an offset, one minute each, no maker fee; filled only when a trade prints through the price."""
from maker import *
j = pd.read_parquet(D / "data/touch_panel.parquet"); g = j.sort_values(["t", "ts"]).groupby("t"); same = g.ts.shift(-1) == j.ts + 60
for c in ("lo", "hi", "vol"): j[c + "1"] = g[c].shift(-1).where(same)
j["day"] = j.c.dt.date; print("rows", len(j), "with a trade in the next minute", round((j.vol1 > 0).mean(), 3), "contracts a day", round(j.vol1.sum() / j.day.nunique()))
for fair in ("P", "mid"):
    for m in (.02, .03, .05, .08):
        b = rest(j, fair, m); line(f"{fair} offset {m}", b, "coin")
    b = rest(j, fair, .05); line("   offset 0.05 by side", b, "side"); line("   by price", b.assign(p=pd.cut(b.cost, [0, .05, .2, .5, .8, .95, 1])), "p"); line("   first fill a market only", b.sort_values(["c", "t", "ts"]).drop_duplicates("t")); line("   on touch", rest(j, fair, .05, True))
    w = b.pl * np.minimum(.1 * b.vol1, 200); print("   dollars at 10% of the minute's trades, 200 contracts at most:", w.groupby(b.day).sum().round(0).tolist())
