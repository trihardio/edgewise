import numpy as np, pandas as pd
from panel import ff
from feat import load, rmean
A = load("sg"); nm = np.load("data/sg_panel.npz", allow_pickle=True)["names"]; dt = pd.DatetimeIndex(A["dates"]); c = ff(A["c"]); v = rmean(np.nan_to_num(A["val"]), 60); tr = rmean(np.isfinite(A["c"]).astype("float32"), 60)
u = (v > 2e4) & (tr > .7) & (A["raw"] > .02); u = pd.DataFrame(u).rolling(40, 1).max().to_numpy() > 0; r = np.zeros_like(c); r[1:] = c[1:] / c[:-1] - 1; r[1:][~u[:-1]] = 0; raw = A["raw"]
i = np.argwhere(np.abs(r) > .6); print("big days", len(i), pd.Series(dt[i[:, 0]].year).value_counts().sort_index().to_dict())
for t, j in i[np.argsort(-np.abs(np.log1p(r[i[:, 0], i[:, 1]])))][:32]: print(dt[t].date(), A["codes"][j], nm[j][:18], raw[t-2:t+3, j].round(3), "x", round(float(1 + r[t, j]), 2), "money x", round(float(np.nan_to_num(A["val"][t, j]) / v[t-1, j]), 1), "gap days", int((~np.isfinite(A["c"][max(0,t-60):t, j])).sum()))
