from pen_lib import *
x = panel(); x.to_parquet(D.parent / "pendle_panel.parquet")
print("ids", x.id.nunique(), "rows", len(x), x.date.min(), x.date.max(), "no price", x.c.isna().mean().round(3), "no yield", x.imp.isna().mean().round(3))
live = x[(x.ttm > 5 / 365) & x.c.notna()]; g = live.groupby("id")
A0 = g.A.median(); usd = A0.between(.95, 1.05); print("usd class", usd.sum(), "of", len(A0)); x["usd"] = x.id.map(usd)
z = live[live.id.map(usd)]; q = z[z.tvl > 1e6]
print("USD: number live, TVL-weighted and median implied yield by quarter"); 
t = q.groupby(q.date.dt.to_period("Q")).apply(lambda d: pd.Series(dict(n=d.id.nunique(), wavg=np.average(d.imp, weights=d.tvl), med=d.imp.median(), p90=d.imp.quantile(.9), tvl=d.groupby("date").tvl.sum().median() / 1e6)), include_groups=False); print(t.round(3).to_string())
# timing check: is the yield stamped d the open or the close of day d?
k = z[(z.vol > 1e5)].copy(); k["eo"] = np.log(k.o * (1 + k.imp) ** k.ttm); k["ec"] = np.log(k.c * (1 + k.imp) ** k.ttm); print("sd of implied par, open vs close", k.eo.std().round(5), k.ec.std().round(5), "near par", k.eo[k.eo.abs() < .01].std().round(5), k.ec[k.ec.abs() < .01].std().round(5))
# held to maturity from the first day with TVL > 2M and 30+ days left: every USD PT, what came back?
r = []
for i, d in x[x.usd].groupby("id"):
    d = d.sort_values("date"); e = d[(d.tvl > 2e6) & (d.ttm > 30 / 365) & d.c.notna()]
    if e.empty: continue
    n = d[(d.date > e.date.iloc[0]) & d.c.notna()]; ex = d.exp.iloc[0]; end = n[n.date <= ex + pd.Timedelta(days=2)]
    if len(end) < 5: continue
    b, s = n.iloc[0], end.iloc[-1]; r.append(dict(name=d.name.iloc[0], chain=d.chain.iloc[0], buy=b.date, exp=ex, last=s.date, imp=b.imp, ttm=b.ttm, p0=b.c, p1=s.c, A=s.A, tvl=e.tvl.max() / 1e6, minp=n.c.min(), y=s.c / b.c - 1))
r = pd.DataFrame(r); r["ann"] = (1 + r.y) ** (365.25 / (r["last"] - r.buy).dt.days.clip(lower=1)) - 1; r.to_parquet(D.parent / "pendle_htm.parquet")
print("held to maturity", len(r), "mean", r.y.mean().round(4), "median ann", r.ann.median().round(4), "losers", (r.y < 0).sum()); print(r.groupby(r.buy.dt.year)[["y", "ann", "imp"]].agg(["mean", "median", "count"]).round(3).to_string())
print(r.sort_values("y").head(14)[["name", "chain", "buy", "exp", "last", "imp", "p0", "p1", "y", "tvl"]].round(3).to_string())
