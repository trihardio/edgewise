"""The night side: predict close to next open from facts of the finished day (walk-forward boosted trees), long the best and short the worst from the closing to the opening auction. -> data/night.parquet"""
import numpy as np, pandas as pd, time
import model2 as M, model4 as G
D = M.D; F = [f for f in M.F if f not in ("xg", "ga", "sgap", "mg", "hg")]; G.F = F + ["news", "erl", "dow", "dom"]
def load(y): x = M.load(y); return x[(x.xg.abs() < .6)].assign(k8=0, er=False).reset_index(drop=True)  # tonight's filings are not known at the close
e = pd.concat([load(y)[F] for y in (2010, 2011, 2012)]); E = {f: np.unique(np.nanquantile(e[f], np.linspace(.005, .995, G.B - 3))) for f in F} | {"news": [.5, 1.5], "erl": [.5, 1.5, 2.5], "dow": [.5, 1.5, 2.5, 3.5], "dom": list(np.arange(1.5, 31))}; XX, YY, out = [], [], []
for y in range(2010, 2027):
    x = load(y); u = np.clip(x.ga.values, -2, 2); u = (u - pd.Series(u).groupby(x.d.values).transform("mean").values).astype(np.float32); X = G.bins(x, E)
    if y >= 2013: x["gn"] = G.fit(np.concatenate(XX), np.concatenate(YY), X); out.append(x[["sym", "d", "gn", "xg", "atr", "adv", "raw", "plow", "r20", "prv", "pret", "oc"]]); print(y, np.corrcoef(x.gn, u)[0, 1].round(4), flush=True)
    XX.append(X); YY.append(u)
o = pd.concat(out); o.to_parquet(D / "night.parquet"); q = pd.read_csv(D / "nasdaqlisted.txt", sep="|"); o["nq"] = o.sym.isin(set(q.Symbol.dropna())); o["pb"] = o.gn * o.atr
for nm, v in (("all $50m", o[o.adv >= 5e7]), ("all $100m", o[o.adv >= 1e8]), ("ndx $50m", o[o.nq & (o.adv >= 5e7)]), ("all $300m", o[o.adv >= 3e8])):
    v = v.reset_index(drop=True); s = v[~(v.plow <= -.10)]
    for m in ("gn", "pb"):
        for k in (5, 10, 20): S = -s[s.groupby("d")[m].rank(method="first") <= k].groupby("d").xg.mean(); L = v[v.groupby("d")[m].rank(method="first", ascending=False) <= k].groupby("d").xg.mean(); f = lambda z: f"{z.mean() * 1e4:5.1f}/{z.mean() / z.std() * 252 ** .5:4.2f}"; print(f"{nm} {m} {k} short {f(S)} long {f(L)} both {f(S + L)} yrs", " ".join(f"{a * 1e4:.0f}" for a in (S + L).groupby(S.index.year).mean()))
