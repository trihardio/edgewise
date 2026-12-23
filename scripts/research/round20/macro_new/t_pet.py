"""Weekly petroleum numbers 2017 on, as first published (LSE calendar): against consensus, and against the season (same weeks of earlier years). Wednesday or Thursday release, signal at that close, filled next close."""
import numpy as np, pandas as pd, base as B, net
e = pd.read_parquet(net.D / "events.parquet"); x = e[(e.reg == "US") & e.name.str.contains("Stock|Refinery|Oil Prod|Imports|Gasoline Prod|Distillate F", case=False, regex=True) & e.name.str.contains("EIA|API|Cushing", case=False)]
g = x.groupby("name").agg(n=("a", "count"), cons=("c", "count"), sd=("a", "std"), first=("t", "min")); print(g[g.n > 300].to_string())
b = B.book(["CRUDE_W", "BRENT-LAST", "HEATOIL", "GASOILINE"], "2015"); days = b.z.index
def ser(nm, col="a"): q = x[x.name == nm].copy(); q["d"] = q.t.dt.normalize(); return q.groupby("d")[col].last().astype(float)
def wk(nm):
    a, c = ser(nm), ser(nm, "c"); s = pd.DataFrame(dict(a=a, c=c)).dropna(subset=["a"]); w = s.index.isocalendar().week.to_numpy(); n = np.full(len(s), np.nan)
    for i in range(len(s)):
        k = [j for j in range(max(0, i - 270), i - 40) if min(abs(w[j] - w[i]), 52 - abs(w[j] - w[i])) <= 2]
        if len(k) >= 8: n[i] = s.a.iloc[k].mean()
    s["anom"] = s.a - n; s["surp"] = s.a - s.c; return s
D = {k: wk(n) for k, n in dict(crude="EIA Crude Oil Stocks Change", gasoline="EIA Gasoline Stocks Change", dist="EIA Distillate Stocks Change").items()}
def known(s): return s.reindex(days.union(s.index)).ffill(limit=8).reindex(days)
def z(s): return (s / s.abs().rolling(156, min_periods=40).mean()).clip(-2, 2)
rows = []; keep = {}
MAP = {"CRUDE_W": ["crude", "gasoline", "dist"], "BRENT-LAST": ["crude", "gasoline", "dist"], "HEATOIL": ["dist"], "GASOILINE": ["gasoline"]}
for col in ("surp", "anom"):
    for n in (1, 4, 8, 13, 26):
        S = {k: d[col].rolling(n, min_periods=max(1, n * 3 // 4)).mean() for k, d in D.items()}; f = pd.DataFrame({m: known(z(-sum(S[k] / S[k].std() for k in q))) for m, q in MAP.items()}).where(b.live); Y = B.single(b, f); y = Y.mean(axis=1); y = y[y.ne(0).idxmax():]; keep[f"{col}{n}"] = f
        rows.append((col, n, B.sr(B.single(b, f, gross=True).mean(axis=1)[y.index]), B.sr(y), B.sr(y[:"2021"]), B.sr(y["2022":]), *[B.sr(Y[m][y.index]) for m in MAP])); B.log("petroleum", f"{col} {n}w", y)
print(pd.DataFrame(rows, columns=["kind", "weeks", "gross", "net", "to21", "22-26"] + list(MAP)).round(2).to_string(index=False)); pd.concat(keep, axis=1).to_parquet(net.D / "f_pet.parquet")
