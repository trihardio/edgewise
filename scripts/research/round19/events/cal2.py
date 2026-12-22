"""Buy before a long Asian closure (4+ weekdays shut), sell after: index map and the US-listed ETF version (which trades through the closure)."""
import numpy as np, pandas as pd, yfinance as yf, pathlib
H = pathlib.Path(__file__).parent; P = pd.read_parquet(H / "data/idx_daily.parquet"); E = {"HK": "EWH", "KR": "EWY", "TW": "EWT", "CN": "FXI"}
f = H / "data/etf.parquet"
if not f.exists(): 
    z = yf.download(list(E.values()) + ["SPY"], start="2000-01-01", auto_adjust=True, progress=False)["Close"]; z.index = pd.to_datetime(z.index).tz_localize(None); z.to_parquet(f)
Z = pd.read_parquet(f); S = Z["SPY"].dropna(); out = []
for c, e in E.items():
    p = P[c].dropna(); p = p[p.shift(1) != p]; i = p.index; bd = np.array([np.busday_count(a, b) for a, b in zip(i[:-1].values.astype("M8[D]"), i[1:].values.astype("M8[D]"))]); z = Z[e].dropna()
    for k in np.where((bd >= 4) & (bd <= 12))[0]:
        if k < 15 or k + 12 >= len(p): continue
        a, b = i[k], i[k + 1]; r = dict(c=c, last=a, reopen=b)
        for u in (10, 5, 3): r[f"i{u}"] = p.iloc[k] / p.iloc[k - u] - 1
        r["gap"] = p.iloc[k + 1] / p.iloc[k] - 1; r["after5"] = p.iloc[k + 6] / p.iloc[k + 1] - 1
        q = z.index.searchsorted(a, "right") - 1; q2 = z.index.searchsorted(b, "right") - 1
        if q > 12 and z.index[q] >= z.index[0] and q2 + 6 < len(z):
            s = S.reindex(z.index).ffill()
            for u in (10, 5, 3): r[f"E{u}"] = z.iloc[q] / z.iloc[q - u] - 1; r[f"X{u}"] = r[f"E{u}"] - (s.iloc[q] / s.iloc[q - u] - 1)
            r["Eshut"] = z.iloc[q2] / z.iloc[q] - 1; r["Xshut"] = r["Eshut"] - (s.iloc[q2] / s.iloc[q] - 1); r["Eall5"] = z.iloc[q2] / z.iloc[q - 5] - 1; r["Eaft5"] = z.iloc[q2 + 5] / z.iloc[q2] - 1
        out.append(r)
o = pd.DataFrame(out); v = [c for c in o if c not in ("c", "last", "reopen")]; g = lambda d: pd.DataFrame(dict(mean=d[v].mean() * 100, win=(d[v] > 0).sum() / d[v].notna().sum() * 100, t=d[v].mean() / d[v].std() * d[v].notna().sum() ** .5, n=d[v].notna().sum())).round(1).T.to_csv(sep=" ")
print(g(o)); print("2015+\n", g(o[o["last"] >= "2015"])); print((o.groupby(o["last"].dt.year)[["E5", "X5", "Eall5"]].mean() * 100).round(1).T.to_csv(sep=" "))
