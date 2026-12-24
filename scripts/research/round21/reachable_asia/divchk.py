import sys, numpy as np, pandas as pd
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1] / "round20/us_arb")); import yh; yh.H = H / "data/yh"
Z = np.load(H / "data/sg_panel.npz", allow_pickle=True); dt = pd.DatetimeIndex(Z["dates"]); codes = Z["codes"]; b = Z["divadj"]; f = np.ones_like(b); f[1:] = b[:-1] / b[1:]; v = np.nan_to_num(Z["val"][-250:]).mean(0); R = []; E = []
for j in np.argsort(-v)[:70]:
    y = yh.day(codes[j] + ".SI") if "#" not in codes[j] else None
    if y is None or len(y) < 1500: continue
    y = y[y.index >= "2012-01-01"]; d = (y["div"] / y.close.shift()); d = d[d > 0]; x = pd.Series(1 - f[:, j], index=dt); fl = pd.Series(Z["xd"][:, j], index=dt); fl = fl[(fl) & (fl.index >= y.index[0])]
    R.append((codes[j], str(Z["names"][j])[:14], len(d), len(fl), round(100 * d.sum(), 1), round(100 * x[x.index >= y.index[0]].sum(), 1), round(100 * d.max(), 1)))
    for t, a in d.items():
        if t in x.index and a < .3: E.append((a, x[t], fl.index.isin([t]).any()))
R = pd.DataFrame(R, columns="code name nY nX sumY sumX maxY".split()); print(R.assign(diff=R.sumY - R.sumX).sort_values("diff").iloc[list(range(5)) + list(range(-9, 0))].to_string(index=False)); E = np.array(E, float); m = E[:, 2] > 0
print("events", len(E), "flagged the same day", int(m.sum()), "mean dividend %", (100 * E[m, 0].mean()).round(2), "mean gap taken %", (100 * E[m, 1].mean()).round(2), "corr", np.corrcoef(E[m, 0], E[m, 1])[0, 1].round(2), "spearman of sums", R.sumY.corr(R.sumX, method="spearman").round(2))
