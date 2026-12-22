import numpy as np, pandas as pd
import carry as C
U = lambda s: pd.Timestamp(s, tz="UTC")
D = C.load(U("2024-01-01"))
t = C.trades(D, 3, .0005, 0.0, 90); t = t[t.t >= "2020-09-01"]
t["net"] = t.basis + t.fund - t.cost
print("where the money comes from, mean a trade: funding %+.2f%%, price gap %+.2f%%, cost -%.2f%%" % tuple(t[["fund", "basis", "cost"]].mean() * 100))
print("biggest price-gap trades:"); print(t.reindex(t.basis.abs().sort_values(ascending=False).index).head(8)[["t", "out", "sym", "basis", "fund", "net"]].round(3).to_string(index=False))
print("net quantiles %", (t.net.quantile([.01, .05, .25, .5, .75, .95, .99]) * 100).round(2).tolist())
for y, g in t.groupby(t.t.dt.year): print(y, f"n{len(g)} win {(g.net>0).mean():.0%} mean {g.net.mean()*100:+.2f}% median {g.net.median()*100:+.2f}% funding only {(g.fund-g.cost).mean()*100:+.2f}%")
c = t[t.basis.abs() < .03]; print(f"only trades with a price gap under 3%: n{len(c)} win {(c.net>0).mean():.0%} mean {c.net.mean()*100:+.2f}%")
print("worst open dip on a trade (one leg): 5th pct %.1f%%, worst %.1f%%" % (t.dip.quantile(.05) * 100, t.dip.min() * 100))
b = (D["po"] / D["so"] - 1)["2020-09-01":]; print("days with a spot-perp gap over 5%%: %d of %d; coins %s" % ((b.abs() > .05).sum().sum(), b.notna().sum().sum(), b.columns[(b.abs() > .05).sum() > 60].str[8:].tolist()[:12]))
open_ = pd.Series(0, D["po"].index)
for q in t.itertuples(): open_[q.t:q.out] += 1
print("pairs open at once by year:", open_["2020-09-01":].groupby(open_["2020-09-01":].index.year).mean().round(0).to_dict(), "max", int(open_.max()))
