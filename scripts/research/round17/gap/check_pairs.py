"""Same token, same hour stamp? For every coin: ratio, and correlation of perp hourly returns with spot returns at lag -1, 0, +1. Usage: check_pairs.py design|sealed"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
Z = np.load(H / f"cache/{sys.argv[1]}.npz")
s, pc, sc, pr = Z["syms"], Z["pc"], Z["sc"], Z["pr"]
R = lambda x: np.diff(np.log(x), axis=0)  # noqa: E731
a, b, g = R(pc), R(sc), pc / sc - 1


def cor(x, y):
    ok = np.isfinite(x) & np.isfinite(y)
    return np.corrcoef(x[ok], y[ok])[0, 1] if ok.sum() > 200 else np.nan


rows = []
for j, c in enumerate(s):
    x = g[:, j]
    f = x[np.isfinite(x)]
    p = pr[:, j]
    rows.append((c, len(f), np.median(f) * 100, np.median(np.abs(f)) * 100, np.percentile(f, 99.9) * 100, f.max() * 100, f.min() * 100, cor(a[:, j], b[:, j]), cor(a[1:, j], b[:-1, j]), cor(a[:-1, j], b[1:, j]),
                 np.isfinite(p).mean() / max(np.isfinite(x).mean(), 1e-9), cor(x, p)))
t = pd.DataFrame(rows, columns="sym hours med absmed p999 max min c0 perp_lags_spot spot_lags_perp prem_cov prem_corr".split())
t.to_csv(H / f"pairs_{sys.argv[1]}.csv", index=False)
print(t.describe().round(3).to_string())
print("suspicious"); print(t[(t.absmed > .5) | (t.c0 < .8) | (t["max"] > 15) | (t["min"] < -30)].round(2).to_string(index=False))
