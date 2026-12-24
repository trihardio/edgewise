from wxlib import *
m = markets(); n = nbs(); n = n[n.d == n.run]; print("forecasts", n.groupby("city").size().to_dict(), "publish hour UTC", (n["pub"].dt.hour + n["pub"].dt.minute / 60).describe()[["50%", "max"]].round(2).to_dict())
a = actual(); k = m[m.x.notna()].groupby(["city", "d"]).x.first().reset_index().merge(a, on=["city", "d"]); print("settled value = climate report:", (k.x == k.act).groupby(k.d.dt.year).mean().round(3).to_dict(), len(k)); f = n.merge(a, on=["city", "d"]).sort_values("d"); f["e"] = f.act - f.fc
print(f.groupby("city").e.agg(["size", "mean", "std"]).round(2).T.to_string(), "| spread told", f.sd.mean().round(2)); f = f.set_index("d")
g = f.groupby("city"); f["bias"] = g.e.transform(lambda s: s.shift(1).ewm(halflife=20, min_periods=10).mean()); f["z2"] = (f.e - f.bias) ** 2 ; f["s"] = np.sqrt(f.groupby("city").z2.transform(lambda s: s.shift(1).ewm(halflife=40, min_periods=10).mean()))
f = f.reset_index().dropna(subset=["s"]); f["mu"] = f.fc + f.bias; f["sig"] = np.sqrt(.5 * f.s ** 2 + .5 * (f.sd * 1.) ** 2); print("after bias: rmse", ((f.act - f.mu) ** 2).mean() ** .5)
q = quotes().merge(m[["t", "city", "d", "lo", "hi", "yes"]], on="t").merge(f[["city", "d", "mu", "sig"]], on=["city", "d"]); t5 = lambda x: stats.t.cdf(x, 6)
q["P"] = t5((q.hi - q.mu) / q.sig / .9) - t5((q.lo - q.mu) / q.sig / .9); q["h"] = ((q.ts - (q.d.astype("datetime64[s]").astype("int64"))) / 3600).round().astype(int); q["mid"] = (q.bid + q.ask) / 2
print("quotes", len(q), "city-days", len(q.groupby(["city", "d"]).size())); q.to_parquet(D / "data/wxq.parquet")
rows = []
for h in (9, 11, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23):
    z = q[(q.h == h)]; ok = z.groupby(["city", "d"]).t.transform("size") == 6; z = z[ok]; s = z.groupby(["city", "d"]).mid.transform("sum"); pm = (z.mid / s).clip(.005, 1); P = z.P.clip(.005, 1); w = z.yes == 1
    r = {"h": h, "days": int(w.sum()), "ll_mkt": -np.log(pm[w]).mean(), "ll_nbm": -np.log(P[w]).mean(), "ll_half": -np.log(((pm * P) ** .5 / ((pm * P) ** .5).groupby([z.city, z.d]).transform("sum"))[w]).mean(), "spr": (z.ask - z.bid).median()}
    for ed in (.05, .1, .2):
        y = z[(z.ask < 1) & (z.P - z.ask - fee(z.ask) > ed)]; k = z[(z.bid > 0) & (z.bid - z.P - fee(z.bid) > ed)]; c = np.r_[y.ask + fee(y.ask), 1 - k.bid + fee(k.bid)]; pay = np.r_[y.yes, 1 - k.yes]; dd = np.r_[y.d, k.d]
        if len(c): pl = pd.Series(pay - c).groupby(dd).sum(); r[f"e{ed}"] = f"{len(c)}:{100 * (pay - c).mean():+.1f}c t{pl.mean() / pl.std() * len(pl) ** .5:+.1f}"
    rows.append(r)
print(pd.DataFrame(rows).round(3).to_string(index=False))
b = q[(q.h.between(9, 23))]; print(b.assign(b=pd.cut(b.mid, [0, .02, .05, .1, .2, .35, .5, .65, .8, .9, .95, .98, 1])).groupby("b", observed=True).agg(n=("yes", "size"), mid=("mid", "mean"), ask=("ask", "mean"), bid=("bid", "mean"), yes=("yes", "mean"), P=("P", "mean")).round(3).to_string())
