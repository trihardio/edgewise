"""November only: price buckets by minute; what is left in the quotes; resting orders. testC.py nov|dec"""
from lib import *
nov = sys.argv[1] == "nov"; j = pd.read_parquet(D / "data/panel.parquet"); j = j[(j.c < "2026-12-01") == nov]; j = j[(j.bid > 0) & (j.ask < 1)].copy(); j["mid"] = (j.bid + j.ask) / 2; j["day"] = j.c.dt.date; print(j.c.min(), j.c.max(), len(j), j.t.nunique())
print(j.groupby("k")[["bid", "ask", "vol"]].agg({"vol": "median"}).join((j.ask - j.bid).groupby(j.k).mean().rename("spread")).round(3).T.to_string())
def ct(x, d): g = x.groupby(d).agg(["sum", "size"]); m = g["sum"].sum() / g["size"].sum(); e = g["sum"] - m * g["size"]; return 100 * m, m * g["size"].sum() / np.sqrt((e ** 2).sum()) if len(g) > 2 else np.nan
j["b"] = pd.cut(j.mid, [0, .03, .06, .1, .2, .3, .4, .5, .6, .7, .8, .9, .94, .97, 1]); ye = j.yes - j.ask - fee(j.ask); no = j.bid - j.yes - fee(j.bid)
for n, x in (("YES", ye), ("NO", no)):
    print(f"buy {n} at the quote, cents after fee (day t), rows = price, columns = minutes"); T = {}
    for (b, kk), g in x.groupby([j.b, pd.cut(j.k, [0, 2, 5, 8, 11, 13, 14])], observed=True): m, t = ct(g, j.day[g.index]); T[(str(b), str(kk))] = f"{m:+.1f}({t:+.1f})"
    print(pd.Series(T).unstack().to_string())
