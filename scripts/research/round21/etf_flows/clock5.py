from clock2 import *
N, S = [c for c in B if c[:3] == "NDX"], [c for c in B if c[:3] == "SPX"]; mixb = (bh["NDX"] + bh["SPX"]) / 2; hx = mixb - rfb
for top in (0, .02, .05, .1, .25, .5, 1): r = roll(N + S, top=top)[0]; e = r - rfb.reindex(r.index); print("pick top", top, st(r), "alpha", nw(e, hx.reindex(e.index)))
r = pd.read_pickle(D / "clock_r.pkl"); e = r - rfb.reindex(r.index); h = hx.reindex(e.index)
for a, b in (("2011", "2015"), ("2016", "2019"), ("2020", "2026"), ("2023", "2026")): print(a, b, st(r[a:b]), "alpha", nw(e[a:b], h[a:b]), "hold", st(mixb.reindex(r.index)[a:b]))
beta = nw(e, h)[2]; ya = ((e - beta * h).groupby(e.index.year).sum() * 100).round(1); print("yearly return beyond", beta, "x market:", ya.to_dict(), "positive years", (ya > 0).sum(), "without best year", round((ya.sum() - ya.max()) / (len(ya) - 1), 1))
al = (e - beta * h); top = al.abs().nlargest(20).index; print("alpha a year without the 10 best and 10 worst days %.1f" % (al[~al.index.isin(al.nlargest(10).index.union(al.nsmallest(10).index))].mean() * 25200), "| without the 10 best days %.1f" % (al.drop(al.nlargest(10).index).mean() * 25200))
z = z_("index", 20)["2011":"2026-12-18"]; stt = pd.Series(np.select([z < -.5, z > .5], ["leave", "arrive"], "mid"), z.index); q = (oo.NDX - rf).reindex(z.index); print("QQQ by corner, % a year and vol", {k: (round(q[stt == k].mean() * 25200, 1), round(q[stt == k].std() * 1587, 1), int((stt == k).sum()), int(((stt == k) & (stt.shift() != k)).sum())) for k in ("leave", "mid", "arrive")})
# volatility fund: SVXY with real prices, held when the crowd leaves stocks and/or buys volatility
u = pd.read_parquet(Path(__file__).resolve().parents[2] / "round19/us_leverage/data/yahoo.parquet", columns=[f"('{a}', 'SVXY')" for a in ("Open", "Close", "Adj Close")]); s = (u.iloc[:, 0] * u.iloc[:, 2] / u.iloc[:, 1]).reindex(IX).ffill(limit=3); sv = s.shift(-2) / s.shift(-1) - 1
f = P["flow"]["VIX"] / G["VIX"].shift(1)
def zv(n, m=500): x = f.rolling(n, min_periods=2).sum(); return (x - x.rolling(m, min_periods=120).mean()) / x.rolling(m, min_periods=120).std()
V = {}; WV = {}
for src, n, th, h in itertools.product(("vix", "index", "sum"), (5, 10, 20, 40), (0, .25, .5, 1), (1, 5)): zz_ = {"vix": zv(n), "index": -z_("index", n), "sum": (zv(n) - z_("index", n)) / 1.4}[src]; w = (zz_ > th).astype(float).rolling(h, min_periods=1).mean(); WV[src, n, th, h] = w; V[f"{src}|{n}|{th}|{h}"] = w * sv + (1 - w) * rf - w.diff().abs() * 5e-4
V = pd.DataFrame(V)["2011-11":"2026-12-18"]; ev = V.sub(rf.reindex(V.index), axis=0); hv = (sv - rf).reindex(V.index); print("SVXY held", st(sv.reindex(V.index)), "by source: mean Sharpe / alpha t", {k: (round(ev[[c for c in V if c.startswith(k)]].apply(lambda x: x.mean() / x.std() * 15.87).mean(), 2), round(np.mean([nw(ev[c], hv)[1] for c in V if c.startswith(k)]), 1)) for k in ("vix", "index", "sum")})
out = []
for y in range(2014, 2027): p_ = ev[:f"{y-1}"]; t = (p_.mean() / p_.std()).nlargest(10).index; out.append(V.loc[str(y), t].mean(axis=1))
x = pd.concat(out); print("SVXY rolling", st(x), "alpha", nw(x - rf.reindex(x.index), hv.reindex(x.index)), "to QQQ", nw(x - rf.reindex(x.index), q.reindex(x.index)), "held", st(sv.reindex(x.index)), (((1 + x).groupby(x.index.year).prod() - 1) * 100).round(0).to_dict())
