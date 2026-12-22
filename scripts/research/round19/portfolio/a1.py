import pandas as pd, numpy as np
from lib import *
R = load(); print("rows", R.shape, R.index[0].date(), R.index[-1].date())
for n in N:
    s = R[n].dropna(); a = stat(s[:END]); b = stat(s["2022":END]); print(f"{n:9} {s.index[0].date()} {s.index[-1].date()} all {a['yr']:6.1f} sr {a['sr']:.2f} dd {a['dd']:.0f} | 2022+ {b['yr']:6.1f} vol {b['vol']:.0f} sr {b['sr']:.2f} dd {b['dd']:.0f} worst day {100*s['2022':END].min():.1f}")
f = R["2022":END].fillna(0).rolling(5).sum().corr(); hi = f.where(np.triu(np.ones(f.shape), 1) > 0).stack(); print(hi[hi > .4].sort_values(ascending=False).round(2).to_string())
g = R["2022":END].fillna(0); P = {p: g[[n for n in N if PL[n] == p]].mean(axis=1) for p in ("cr", "id", "us")}; print(pd.DataFrame(P).rolling(5).sum().corr().round(2))
