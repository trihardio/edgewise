import numpy as np, pandas as pd
from panel import ff, dead
from feat import load, rmean
A = load("au"); dt = pd.DatetimeIndex(A["dates"]); c = ff(A["c"]); o=ff(A["o"]); v = rmean(np.nan_to_num(A["val"]), 60); tr = rmean(np.isfinite(A["c"]).astype("float32"), 60)
u = (v > 2e5) & (tr > .85) & (A["raw"] > .05); r = np.zeros_like(c); r[1:] = c[1:] / c[:-1] - 1; r[1:][~u[:-1]] = 0
i = np.argwhere(np.abs(r) > .7); print("big days in the universe", len(i)); print(pd.Series(dt[i[:, 0]].year).value_counts().sort_index().to_dict())
raw = A["raw"]
for t, j in i[np.argsort(-np.abs(r[i[:, 0], i[:, 1]]))][:14]: print(dt[t].date(), A["codes"][j], "raw", raw[t-2:t+3, j].round(3), "adj", round(float(r[t, j]), 2), "val x", round(float(np.nan_to_num(A["val"][t, j]) / v[t-1, j]), 1))
G = pd.read_parquet("data/au_gaps.parquet"); inu = u[np.maximum(G.t.to_numpy() - 1, 0), G.j.to_numpy()]; g = G[inu]; print("gaps in universe", len(g), "called split", int(g.split.sum()))
s = g[g.split]; print(s.groupby("y").size().to_dict()); print(pd.cut(s.g, [0, .1, .19, .3, .45, .55, 1.9, 2.1, 5.5, 11, 1000]).value_counts().sort_index().to_dict()); print(s.sample(14, random_state=1)[["date", "code", "g", "money"]].round(2).to_string())
n = g[~g.split]; print("news", pd.cut(n.g, [0, .3, .45, .55, 1.9, 2.1, 5, 1000]).value_counts().sort_index().to_dict())
