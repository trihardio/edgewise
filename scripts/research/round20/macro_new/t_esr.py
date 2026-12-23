"""Weekly US export sales against the season (new: 1990 on). Week ends Thursday, printed the next Thursday 8:30 New York; used from that Friday's close, filled a day later."""
import os, numpy as np, pandas as pd, base as B, net
E = pd.read_parquet(net.D / ("esr_all.parquet" if os.environ.get("ESR") == "all" else "esr.parquet")); MAP = {"CORN": "401", "SOYBEAN": "801", "SOYMEAL": "901", "SOYOIL": "902", "WHEAT": "107", "REDWHEAT": "101", "COTTON2": "1404", "RICE": "1505", "LIVECOW": "1701", "LEANHOG": "1702"}
MAP = {k: v for k, v in MAP.items() if v in E.index.get_level_values(0)}; b = B.book(list(MAP), "1994"); MK = list(b.z); days = b.z.index
def avail(w):
    """Day the number could be used. The 2013 and 2018-19 shutdowns delayed the reports."""
    d = w + pd.Timedelta(days=8); d = d.where(~((w >= "2013-09-26") & (w <= "2013-10-24")), pd.Timestamp("2013-11-01")); d = d.where(~((w >= "2018-12-20") & (w <= "2019-02-14")), pd.Timestamp("2019-02-25")); return d.where(~((w >= "2025-09-25") & (w <= "2025-12-18")), pd.Timestamp("2026-01-05"))
def known(s): x = s.dropna().copy(); x.index = pd.DatetimeIndex(avail(pd.Series(x.index)).values); x = x[~x.index.duplicated(keep="last")]; return x.reindex(days.union(x.index)).ffill(limit=12).reindex(days)
def anom(x, yrs=5, w=2):
    """Same week of the year in the five years before, plus or minus w weeks: value less mean, over the usual size."""
    v = x.to_numpy(); n = len(v); o = np.full(n, np.nan)
    for i in range(52 * 3 + w, n):
        ix = [i - round(52.18 * y) + j for y in range(1, yrs + 1) for j in range(-w, w + 1)]; ix = [k for k in ix if 0 <= k < n]; q = v[ix]; q = q[~np.isnan(q)]
        if len(q) >= 12: o[i] = v[i] - q.mean()
    return pd.Series(o, x.index)
def feats(c):
    d = E.loc[c]; d = d[d.index >= "1990-01-04"]; d = d.reindex(pd.date_range(d.index[0], d.index[-1], freq="7D")); ns = (d.net.fillna(0) + d.nnet.fillna(0)); ex = d.exp.fillna(0); own = d.out.ffill(limit=2) + d.nout.fillna(0); yr = ex.rolling(260, min_periods=100).mean().shift(1).clip(lower=1); f = {}
    for n in (1, 4, 13, 26, 52): f[f"sales {n}w"] = anom(ns.rolling(n).sum()) / yr / n
    for n in (4, 13, 26, 52): f[f"shipped {n}w"] = anom(ex.rolling(n).sum()) / yr / n
    f["owed"] = anom(own) / yr; f["owed, change 4w"] = f["owed"].diff(4); f["owed, change 13w"] = f["owed"].diff(13); lc = np.log((own + ex.rolling(26).sum()).clip(lower=1)); f["sold and shipped, log"] = anom(lc)
    return f
FE = {k: feats(v) for k, v in MAP.items() if k in MK}; Z = {}
for s in FE["CORN"]:
    f = pd.DataFrame({k: known(FE[k][s]) for k in FE}); Z[s] = (f / f.abs().rolling(750, min_periods=200).mean()).clip(-2, 2)
Z["mean of all"] = sum(Z[k].fillna(0) for k in Z if k != "sales 1w") / (len(Z) - 1); Z["mean of all"] = Z["mean of all"].where(Z["owed"].notna())
Z["shock not in price"] = Z["sales 13w"] - (lambda t: (t / t.abs().rolling(750, min_periods=200).mean()).clip(-2, 2))(b.z.rolling(63).sum())
Z["against each other: owed"] = Z["owed"].sub(Z["owed"].mean(axis=1), axis=0); Z["against each other: sales 13w"] = Z["sales 13w"].sub(Z["sales 13w"].mean(axis=1), axis=0)
END = "2025-07-15"; mean = lambda y, f: y.where(f.shift(2).notna()).mean(axis=1)["1994":END]
if __name__ == "__main__":
    print(MK, str(Z["owed"].dropna(how="all").index[0])[:10]); rows = []; Y = {}
    for s, f in Z.items():
        y = B.single(b, f); g = mean(B.single(b, f, gross=True), f); a = mean(y, f); Y[s] = a; B.log("export_sales", s, a); rows.append([s, B.sr(g), B.sr(a), B.sr(a[:"2004"]), B.sr(a["2005":"2014"]), B.sr(a["2015":]), *[B.sr(y[k][:END].where(f[k].shift(2).notna())) for k in MK]])
    print(pd.DataFrame(rows, columns=["signal", "gross", "net", "94-04", "05-14", "15-25", *[k[:6] for k in MK]]).round(2).to_string(index=False))
