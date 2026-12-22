"""Holiday and calendar effects on stock indexes (Yahoo, public). Holiday = a weekday gap in the index's own calendar, so only announced closures count."""
import pathlib, numpy as np, pandas as pd, yfinance as yf
H = pathlib.Path(__file__).parent; F = H / "data/idx_daily.parquet"
T = {"^JKSE": "ID", "^GSPC": "US", "^IXIC": "NQ", "^HSI": "HK", "^N225": "JP", "^KS11": "KR", "^TWII": "TW", "^STI": "SG", "^KLSE": "MY", "^BSESN": "IN", "^AXJO": "AU", "^FTSE": "UK", "^GDAXI": "DE", "^FCHI": "FR", "^BVSP": "BR", "^MXX": "MX", "000001.SS": "CN", "^SET.BK": "TH", "PSEI.PS": "PH", "GC=F": "GOLD", "BTC-USD": "BTC"}
if not F.exists():
    d = {}
    for t, n in T.items():
        try: z = yf.Ticker(t).history(start="1990-01-01", auto_adjust=True); d[n] = pd.Series(z.Close.values, index=pd.to_datetime([k.date() for k in z.index]))
        except Exception as e: print(t, repr(e)[:60])
    pd.DataFrame(d).to_parquet(F)
P = pd.read_parquet(F); print({c: str(P[c].first_valid_index())[:7] for c in P})
def f(name, r, w, s=None):
    a, b = r[w].dropna(), r[~w].dropna(); g = lambda q: q.mean() * 1e4; late = a[a.index >= "2015"]
    return f"{name} n{len(a)} {g(a):+.0f}bp (other {g(b):+.0f}) t{(a.mean()-b.mean())/a.std()*len(a)**.5:.1f} 2015+ {g(late):+.0f}bp n{len(late)}"
for c in P.columns[:-1]:
    p = P[c].dropna(); p = p[p.shift(1) != p]; r = p.pct_change(); i = p.index; bd = np.array([np.busday_count(a, b) for a, b in zip(i[:-1].values.astype("M8[D]"), i[1:].values.astype("M8[D]"))])
    nxt = pd.Series(np.append(bd, 1), index=i); pre = nxt.between(2, 12); post = pd.Series(np.insert(bd, 0, 1), index=i).between(2, 12); long = nxt.between(4, 12); plong = pd.Series(np.insert(bd, 0, 1), index=i).between(4, 12)
    print(c, "|", f("pre", r, pre), "|", f("post", r, post), "|", f("pre-long", r, long), "|", f("post-long", r, plong))
