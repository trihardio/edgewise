"""First look: what does each on-chain state say about the next day's return, inside and outside the plain trend? Both halves shown."""
import sys, numpy as np, pandas as pd
from lib import LAG, log
from sig import signals, load
a = sys.argv[1]; b = load(a); p = b.PriceUSD; r = p.pct_change(); S = signals(b).shift(LAG)
tr = sum((p > p.rolling(n).mean()).astype(float) for n in (50, 100, 150, 200)).shift(1) / 4; on = tr >= .5
r = r["2012":] if a == "btc" else r["2016-06":]; mid = r.index[len(r) // 2]; rows = []
def gap(x, m):  # yearly return gap between the states, and a t-value on 20-day blocks
    x = x[m & r.notna()]; q = r[x.index]; hi = x > 0
    if hi.sum() < 60 or (~hi).sum() < 60: return np.nan, np.nan
    e = pd.Series(np.where(hi, q - q[~hi].mean(), 0), x.index); g = q[hi].mean() - q[~hi].mean()
    k = (np.arange(len(q)) // 20); s1 = (q - q[hi].mean()).where(hi, 0).groupby(k).sum() / hi.sum(); s0 = (q - q[~hi].mean()).where(~hi, 0).groupby(k).sum() / (~hi).sum()
    return g * 365 * 100, g / np.sqrt(((s1 - s0) ** 2).sum())
for k in S:
    x = S[k].reindex(r.index).dropna(); o = [k, round((x > 0).mean(), 2)]
    for m in (on.reindex(x.index), ~on.reindex(x.index), on.reindex(x.index) & (x.index < mid), on.reindex(x.index) & (x.index >= mid)): g, t = gap(x, m); o += [g, t]
    rows.append(o)
o = pd.DataFrame(rows, columns="sig up on tOn off tOff on1 t1 on2 t2".split()).round(1).sort_values("tOn"); print(a, "mid", mid.date(), "rows", len(o)); print(o[(o.tOn.abs() > 1.3) | (o.tOff.abs() > 1.6)].to_string(index=False))
log(f"state look {a}", [dict(name=x.sig, note=f"tOn {x.tOn} tOff {x.tOff}") for x in o.itertuples()])
