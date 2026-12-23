"""Currency panel: ECB fixing (1999 on), dollars per unit, funding from policy rates once loaded. Position decided on day t, filled at the fixing of t+1."""
import os, numpy as np, pandas as pd, net
K0 = float(os.environ.get("K", 1))
R19 = net.D.parents[2] / "round19" / "macro" / "data"
# one side, basis points: half spread plus commission on an institutional-style retail account; NDF currencies dearer
BP = dict(EUR=.7, JPY=.8, GBP=.9, AUD=1, CAD=1, CHF=1.2, NZD=1.5, SEK=2, NOK=2.5, SGD=1.5, CNY=2, MXN=2.5, ZAR=4, PLN=3, HUF=4, CZK=3.5, ILS=4, KRW=4, INR=4, BRL=5, IDR=8, PHP=7, THB=5, MYR=8, TRY=12, RON=6)
G10 = ["EUR", "JPY", "GBP", "AUD", "CAD", "CHF", "NZD", "SEK", "NOK"]
def spot():
    e = pd.read_parquet(R19 / "x_ecb.parquet"); u = pd.DataFrame({c: (e["USD"] if c == "EUR" else e["USD"] / e[c]) for c in BP if c == "EUR" or c in e}); return u[u.EUR.notna()]
def sr(y): y = y.dropna(); return float(y.mean() / y.std() * np.sqrt(252)) if len(y) > 60 and y.std() > 0 else np.nan
def run(f, r, bp=BP, lag=2, k=K0, detail=False):
    """f: risk units per currency (signal known at the end of day t); inverse-vol sized; daily return at 1x of summed |weights| times 1."""
    vol = r.ewm(span=60, min_periods=40).std(); w = f / vol / 100; w = w.clip(-5, 5)
    g = w.abs().sum(axis=1).rolling(250, min_periods=20).mean().shift(1); w = w.div(g.where(g > 1e-9), axis=0).clip(-1, 1)   # gross about 1
    h = w.shift(lag).fillna(0); c = pd.Series(bp) / 1e4
    tr = (h.diff().abs() * c.reindex(h.columns)).sum(axis=1); y = (h * r.fillna(0)).sum(axis=1) - k * tr
    return (y, h) if detail else y
def runm(f, r, bp=BP, k=K0, every=21, off=0, vs=250, detail=False):
    """Slow version: inverse of one-year volatility, positions reset every `every` trading days, average over the starting offsets when off is None."""
    if off is None: return pd.concat([runm(f, r, bp, k, every, o, vs) for o in range(0, every, max(every // 4, 1))], axis=1).mean(axis=1)
    vol = r.rolling(vs, min_periods=100).std().clip(lower=.001); w = f / vol; w = w.div(w.abs().sum(axis=1).replace(0, np.nan), axis=0)
    keep = (np.arange(len(w)) % every) == off; w = w.where(pd.Series(keep, w.index), axis=0).ffill(limit=every + 1); h = w.shift(2).fillna(0); c = pd.Series(bp) / 1e4
    y = (h * r.fillna(0)).sum(axis=1) - k * (h.diff().abs() * c.reindex(h.columns)).sum(axis=1); return (y, h) if detail else y
