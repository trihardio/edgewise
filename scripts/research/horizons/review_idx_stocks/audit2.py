import numpy as np, pandas as pd
from data import load, adjusted, ROOT
w = load(); x, c, last, p, first = adjusted(w); D = x.index; n = len(D)
lv = c.apply(pd.Series.last_valid_index)
gone = lv[lv < D[-1]]
v = w["volume"]
out = []
for k, d in gone.items():
    i = D.get_loc(d); tv = v[k].iloc[:i+1]; lt = tv[tv > 0].index.max()
    out.append((k, str(d.date()), c[k][d], str(lt.date()) if pd.notna(lt) else None, n-1-i))
print("vanish", len(out)); print(" ".join(f"{a}|{b}|{e:.0f}|{l}|{g}" for a, b, e, l, g in out))
g = c.notna(); inner = 0; gaps = []
for k in c:
    s = g[k].loc[first[k]:lv[k]]
    if (~s).any(): gaps.append((k, int((~s).sum())))
print("stocks with missing days inside", len(gaps), sorted(gaps, key=lambda a: -a[1])[:15])
print("days with few rows", g.sum(1)[g.sum(1) < g.sum(1).rolling(20, center=True, min_periods=1).median()*.95].to_dict())
