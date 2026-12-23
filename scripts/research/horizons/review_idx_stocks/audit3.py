import numpy as np, pandas as pd
from data import load, adjusted
w = load(); x, c, last, p, first = adjusted(w); D = x.index
s = np.exp(x.diff()).where(last.notna()) - 1
big = (s.abs() > .355) & (last >= 50); jj = big.to_numpy().nonzero()
b = pd.DataFrame({"d": D[jj[0]].strftime("%F"), "k": x.columns[jj[1]], "last": last.to_numpy()[jj], "ref": p.to_numpy()[jj], "close": c.to_numpy()[jj], "vol": w["volume"].to_numpy()[jj]})
b["age"] = [D.get_loc(d) - D.get_loc(first[k]) for d, k in zip(b.d, b.k)]
print("adjusted move over 35.5% from Rp 50+:", len(b)); print(b.to_string(index=False)[:1200])
m = w["volume"]; a = D.get_loc("2024-12-30")
print(pd.DataFrame({"c": c["MFIN"], "p": p["MFIN"], "v": m["MFIN"], "x": x["MFIN"]}).iloc[a-4:a+4].to_string())
q = c["MFIN"]; f = p["MFIN"]/last["MFIN"]; print("MFIN ca", f[(f-1).abs() > .005].to_dict())
for k in ("RMBA", "CNTX", "MITI"):
    g = p[k]/last[k]; print(k, "ca", {str(i.date()): round(v,3) for i, v in g[(g-1).abs() > .005].items()}, "traded days", int((m[k] > 0).sum()), "last traded", str(m[k][m[k] > 0].index.max())[:10], "closes at last trade / at end", c[k][m[k][m[k] > 0].index.max()], c[k].dropna().iloc[-1])
# splits missed: Yahoo's split-adjusted closes against ours, day by day
from data import ROOT
y = pd.read_parquet(ROOT/"data/cache/brief/idx_daily.parquet", columns=["close"])["close"].unstack("symbol"); y.columns = [k.removesuffix(".JK") for k in y]
y.index = pd.DatetimeIndex(y.index).astype("datetime64[ns]"); K = y.columns.intersection(x.columns); print("yahoo", y.shape, y.index[0].date())
yy = np.log(y[K].where(y[K] > 0)).reindex(D); on = yy.notna() & x[K].notna() & yy.shift(1).notna() & x[K].shift(1).notna()
df = (yy.diff() - x[K].diff()).where(on); h = (df.abs() > .08); hh = h.to_numpy().nonzero()
o = pd.DataFrame({"d": D[hh[0]].strftime("%F"), "k": K[hh[1]], "last": last[K].to_numpy()[hh], "ref": p[K].to_numpy()[hh], "close": c[K].to_numpy()[hh], "yahoo_less_ours": df.to_numpy()[hh].round(3)})
o = o[o["last"] >= 50]
print("moves differing from Yahoo by over 8%:", len(o), "of", int(on.sum().sum()), "| where ours is the bigger move", int((abs(np.log(o.close/o.ref)) > .3).sum())); print(o.sort_values("yahoo_less_ours", key=abs, ascending=False).head(14).to_string(index=False))
