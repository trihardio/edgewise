"""Low water on the Mississippi (USGS daily flow at St. Louis): barges carry less, farm prices fall, export prices rise. Which way do the futures go afterwards?"""
import io, numpy as np, pandas as pd, base as B, net
def rd(f, want):
    L = [l.rstrip("\n").split("\t") for l in open(net.RAW / f) if not l.startswith("#")]; h = L[0]; j = [i for i, c in enumerate(h) if want in c and not c.endswith("_cd")][0]
    s = pd.Series([pd.to_numeric(l[j], errors="coerce") if len(l) > j else np.nan for l in L[2:]], pd.to_datetime([l[2] for l in L[2:]])); return s[~s.index.duplicated()].asfreq("D")
q = np.log(rd("usgs_stlouis.txt", "00060").clip(lower=1000)).ffill(limit=5); print("flow", q.index[0], q.index[-1], "missing", int(q.isna().sum()), "min", float(np.exp(q.min())))
doy = np.minimum(q.index.dayofyear, 365); sm = q.rolling(31, min_periods=20).mean(); n = pd.Series(np.nan, q.index); s = n.copy()
T = pd.DataFrame({"y": q.index.year, "d": doy, "v": sm.to_numpy()}).pivot_table(index="y", columns="d", values="v"); m, sd = T.rolling(20, min_periods=6).mean().shift(1), T.rolling(20, min_periods=6).std().shift(1)
n = pd.Series([m.at[a, c] if a in m.index and c in m.columns else np.nan for a, c in zip(q.index.year, doy)], q.index); s = pd.Series([sd.at[a, c] if a in sd.index and c in sd.columns else np.nan for a, c in zip(q.index.year, doy)], q.index)
a = ((q.rolling(7).mean() - n) / s).clip(-3, 3); b = B.book(["CORN", "SOYBEAN", "WHEAT", "SOYMEAL"], "1998"); days = b.z.index; kn = lambda x: x.shift(2).reindex(days.union(x.index)).ffill(limit=5).reindex(days)
S = {"water low": -kn(a), "water low, harvest (Sep-Dec)": -kn(a).where(days.month >= 9, 0), "water falling 30d": -kn(a.diff(30)), "very low (z<-1)": kn((a < -1).astype(float)), "very high (z>1.5)": kn((a > 1.5).astype(float))}; rows = []
for k, f in S.items():
    f = pd.DataFrame({c: f for c in b.z}).where(b.live); Y = B.single(b, f)["2002":]; y = Y.mean(axis=1); B.log("river", k, y); rows.append([k, B.sr(B.single(b, f, gross=True)["2002":].mean(axis=1)), B.sr(y), B.sr(y[:"2009"]), B.sr(y["2010":"2017"]), B.sr(y["2018":]), *[B.sr(Y[c]) for c in Y]])
print(pd.DataFrame(rows, columns=["signal", "gross", "net", "to09", "10-17", "18-26", *b.z.columns]).round(2).to_string(index=False))
