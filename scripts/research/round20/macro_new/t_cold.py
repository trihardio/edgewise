"""Meat, butter, cheese and juice in cold storage against the season (first prints 1995 on): does scarcity pay on futures and on meat shares?"""
import numpy as np, pandas as pd, base as B, net
d = pd.read_parquet(net.D / "cold.parquet"); d = d.reindex(pd.date_range(d.index[0], d.index[-1], freq="ME")); rel = d.rel.fillna(pd.Series(d.index + pd.Timedelta(days=55), d.index))
m, p = B.L.load(maxcost=9, ext=False); U = [x for x in ("LEANHOG", "LIVECOW", "FEEDCOW", "BUTTER", "CHEESE", "OJ") if x in m.index]; b = B.L.Book(m.loc[U], {k: v[U]["1995":] for k, v in p.items()}); days = b.z.index
m2, p2 = B.L.load(ext=True); V = [x for x in ("LEANHOG", "LIVECOW", "FEEDCOW") if x in m2.index]; b2 = B.L.Book(m2.loc[V], {k: v[V]["1995":] for k, v in p2.items()})
def known(s, dd): x = s.copy(); x.index = pd.DatetimeIndex(rel.reindex(x.index)); x = x.dropna(); x = x[~x.index.duplicated(keep="last")].sort_index(); return x.reindex(dd.union(x.index)).ffill(limit=30).reindex(dd)
def feats(k):
    n, y, a = np.log(d[f"{k}_now"]), np.log(d[f"{k}_ya"]), np.log(d[f"{k}_ma"]); s5 = pd.concat([n.shift(12 * j) for j in range(1, 6)], axis=1).mean(axis=1).where(n.shift(36).notna()); c1 = n - a; an = n - s5; cs = c1 - pd.concat([c1.shift(12 * j) for j in range(1, 6)], axis=1).mean(axis=1).where(c1.shift(36).notna())
    return {"level against 5 years": -an, "level against last year": -(n - y).clip(-1, 1), "month change against season": -cs, "3 month change against season": -cs.rolling(3).sum(), "6 month change against season": -cs.rolling(6).sum()}
PAIR = [("pork", "LEANHOG"), ("bellies", "LEANHOG"), ("hams", "LEANHOG"), ("beef", "LIVECOW"), ("beef", "FEEDCOW"), ("butter", "BUTTER"), ("cheese", "CHEESE"), ("oj", "OJ")]
yv = pd.read_parquet(net.D / "yf.parquet"); SH = {t: yv[f"{t}|Close"].dropna().pct_change(fill_method=None).clip(-.4, .4) for t in ("PPC", "TSN", "HRL", "CALM") if f"{t}|Close" in yv}; spy = yv["SPY|Close"].dropna().pct_change(fill_method=None); PS = [("chicken", "PPC"), ("chicken", "TSN"), ("pork", "TSN"), ("turkey", "HRL"), ("eggs", "CALM")]; rows = []; Y = {}
def nz(f): return (f / f.abs().rolling(750, min_periods=200).mean()).clip(-2, 2)
for k, mk in PAIR:
    if mk not in U and mk not in V: continue
    bk = b2 if mk in V else b
    for s, f in feats(k).items():
        z = nz(known(f, bk.z.index)); h = pd.DataFrame({q: z if q == mk else np.nan for q in bk.z}); y = B.single(bk, h)[mk].where(z.shift(2).notna()); g = B.single(bk, h, gross=True)[mk].where(z.shift(2).notna()); Y[f"{k} {mk}", s] = y; rows.append([f"{k} {mk}", s, B.sr(g), B.sr(y), B.sr(y[:"2009"]), B.sr(y["2010":"2017"]), B.sr(y["2018":])])
for k, t in PS:
    if t not in SH: continue
    r = SH[t]; be = (r.rolling(250, min_periods=120).cov(spy) / spy.rolling(250, min_periods=120).var()).shift(1).clip(0, 3); x = (r - be * spy).dropna(); v = x.ewm(span=60, min_periods=40).std().shift(1)
    for s, f in feats(k).items():
        z = nz(known(f, x.index)); h = z.shift(2); y = (h * x / v - B.K * .001 * (h / v).diff().abs()).where(h.notna()); Y[f"{k} {t}", s] = y; rows.append([f"{k} {t}", s, B.sr((h * x / v).where(h.notna())), B.sr(y), B.sr(y[:"2009"]), B.sr(y["2010":"2017"]), B.sr(y["2018":])])
for (a, s), y in Y.items(): B.log("cold_storage", f"{a} {s}", y)
o = pd.DataFrame(rows, columns="stock_and_market signal gross net to09 10-17 18-26".split()); print(o.round(2).to_string(index=False)); D = pd.DataFrame(Y).sort_index()
for s in feats("pork"): y = D.xs(s, axis=1, level=1); fut = y[[c for c in y if c.split()[1] in U + V]].mean(axis=1); sh = y[[c for c in y if c.split()[1] in SH]].mean(axis=1); print(s, "| futures together", [round(B.sr(q), 2) for q in (fut, fut[:"2009"], fut["2010":"2017"], fut["2018":])], "| shares together", [round(B.sr(q), 2) for q in (sh, sh[:"2009"], sh["2010":"2017"], sh["2018":])])
