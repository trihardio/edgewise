"""Policy-rate currency book, final form: 14 published facts per country (rate, its change, real rate, value, momentum, trade balance, reserves), alone and in pairs; each January the choice uses earlier years only."""
import sys, itertools; exec(compile(open(__import__("net").D.parent / "t_fx4.py").read().split("base = go(")[0], "fx4", "exec"))
import numpy as np, pandas as pd
ALL = list(R); ISO = dict(EUR="EMU", JPY="JPN", GBP="GBR", AUD="AUS", CAD="CAN", CHF="CHE", NZD="NZL", SEK="SWE", NOK="NOR", MXN="MEX", ZAR="ZAF", PLN="POL", HUF="HUN", CZK="CZE", ILS="ISR", KRW="KOR", INR="IND", BRL="BRA", IDR="IDN", PHP="PHL", THB="THA", MYR="MYS", TRY="TUR", CLP="CHL", COP="COL", CNY="CHN", RUB="RUS", PEN="PER", RON="ROU", ISK="ISL")
g = pd.read_parquet(net.D / "gem.parquet")
def pub(d, lag): d = pd.DataFrame({c: d[i] for c, i in ISO.items() if i in d}); d.index = pd.DatetimeIndex(d.index) + pd.Timedelta(days=lag); return d.reindex(days.union(d.index)).ffill(limit=90).reindex(days)
X, M, RS = g.loc["x"], g.loc["m"], g.loc["res"]; tb = (X - M).rolling(12, min_periods=10).sum() / (X + M).rolling(12, min_periods=10).sum(); lr = np.log(RS.where(RS > 0))
real = P - I; vv = R.rolling(120, min_periods=80).std() * np.sqrt(252); mom = lambda n: np.log(S).diff(n)
F = {"carry": car, "carry per risk": car / vv, "real rate": sub(real), "rate change 3m": sub(P - P.shift(63)), "rate change 6m": sub(P - P.shift(126)), "rate change 12m": hk, "inflation falling": -sub(I - I.shift(252)), "cheap (5y)": -(Q - Q.rolling(1260, min_periods=750).mean()).drop(columns="USD"),
     "momentum 12m": mom(252), "momentum 3m": mom(63), "trade balance": pub(tb, 75), "trade balance change 12m": pub(tb.diff(12), 75), "reserves growing 12m": pub(lr.diff(12), 45), "reserves growing 3m": pub(lr.diff(3), 45)}
F = {k: rk(v.reindex(columns=ALL).where(ok)) for k, v in F.items()}
V = {k: v for k, v in F.items()}; V.update({f"{a} + {b}": F[a] + F[b] for a, b in itertools.combinations(F, 2)})
def cen(z, U=ALL): q = rk(z.reindex(columns=U).where(ok[U])); return q.sub(q.mean(axis=1), axis=0).where(q.notna().sum(axis=1) >= 6).fillna(0)
bp0 = pd.Series(fxp.BP) / 1e4
def pos(q, U=ALL):
    """Average of five monthly start days, weights sum to 1 in absolute value, filled a day after the signal."""
    vol = R[U].rolling(250, min_periods=100).std().clip(lower=.001); w = q / vol; w = w.div(w.abs().sum(axis=1).replace(0, np.nan), axis=0); n = np.arange(len(w)) % 21; H = 0
    for o in range(0, 21, 5): H = H + w.where(pd.Series(n == o, w.index), axis=0).ffill(limit=22).fillna(0) / 5
    return H.shift(2).fillna(0)
def pay(h, k=None, mark=0.0): k = B.K if k is None else k; return (h * R[h.columns].fillna(0)).sum(axis=1) - k * (h.diff().abs() * bp0.reindex(h.columns)).sum(axis=1) - mark * h.abs().sum(axis=1) / 252
st = lambda y: [y.mean() * 25200, y.std() * 1587, B.sr(y), B.sr(y[:"2009"]), B.sr(y["2010":"2017"]), B.sr(y["2018":]), 100 * ((1 + y).cumprod() / (1 + y).cumprod().cummax() - 1).min()]
if __name__ == "__main__":
    HH = {k: pos(cen(z)) for k, z in V.items()}; Y = pd.DataFrame({k: pay(h) for k, h in HH.items()})["1996":]; Y2 = pd.DataFrame({k: pay(h, 2) for k, h in HH.items()})["1996":]; YM = pd.DataFrame({k: pay(h, 1, .01) for k, h in HH.items()})["1996":]
    for k in Y: B.log("fx_rolling_grid", k, Y[k])
    print(pd.DataFrame({k: st(Y[k]) for k in F}, index="%yr vol SR to09 10-17 18-26 DD".split()).T.round(2).to_string()); s = Y.mean() / Y.std() * 15.87; print("grid of", len(s), "share positive", round((s > 0).mean(), 2), "median", round(s.median(), 2)); print(s.nlargest(8).round(2).to_dict())
    def chain(E, pick, start=2003):
        r = []; used = {}
        for a in range(start, 2027):
            p = Y[Y.index.year < a]; p = p.loc[:, p.count() > 1200]; q = p.mean() / p.std(); ix = pick(q); used[a] = list(ix)[:2]; r.append(E.loc[E.index.year == a, list(ix)].mean(axis=1))
        return pd.concat(r), used
    PK = {"best one": lambda q: q.nlargest(1).index, "best 5": lambda q: q.nlargest(5).index, "best 20": lambda q: q.nlargest(20).index, "all positive": lambda q: q[q > 0].index, "all 105": lambda q: q.index}; rows = []; CH = {}
    for k, f in PK.items():
        c, u = chain(Y, f); CH[k] = c; c2, cm = chain(Y2, f)[0], chain(YM, f)[0]; yy = c.groupby(c.index.year).sum(); rows.append([k, *st(c), B.sr(c2), B.sr(cm), B.sr(c[c.index.year != yy.idxmax()]), int((yy > 0).sum()), len(yy)]); B.log("fx_rolling", k, c)
        if k == "best one": print("picks", u)
    print(pd.DataFrame(rows, columns="rolling %yr vol SR to09 10-17 18-26 DD 2xcost mark1% noBest yrs+ yrs".split()).round(2).to_string(index=False)); print("best 5 by year %", (100 * CH["best 5"].groupby(CH["best 5"].index.year).sum()).round(1).to_dict())
    em = R[[c for c in ALL if c not in fxp.G10]].where(ok).mean(axis=1)["2003":]; print("hold every EM currency", np.round(st(em), 2)); print("hold every currency", np.round(st(R[ALL].where(ok).mean(axis=1)["2003":]), 2))
    rng = np.random.default_rng(3); z = V["carry + rate change 12m"]; real_ = B.sr(pay(pos(cen(z)))["2003":]); sh = []
    for _ in range(150): sh.append(B.sr(pay(pos(cen(pd.DataFrame(z.to_numpy()[:, rng.permutation(len(ALL))], z.index, ALL))))["2003":]))
    print("signals dealt to random countries: real", round(real_, 2), "median", round(np.median(sh), 2), "95%", round(np.percentile(sh, 95), 2), "share above", np.mean(np.array(sh) >= real_)); pd.DataFrame(CH).to_parquet(net.D / "fx6_chain.parquet"); Y.to_parquet(net.D / "fx6_grid.parquet")
