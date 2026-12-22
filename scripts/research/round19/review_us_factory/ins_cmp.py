"""Lab events against mine, one by one: coverage, prices, trade returns. Then the lab's scores on my prices in my simulator."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from ins_book import *
M = np.load(L / "meta.npz"); md, ck = M["days"], M["ciks"]; off = int(np.searchsorted(days, md[0]))
g = pd.read_parquet(L / "fe.parquet").sort_values("k"); g = g[(g.p >= 2) & ~(g.dv20 < 2e5) & (g.val30 > 5e4) & (g.mc < 5e9) & (g.nod >= 1)].copy(); z = np.load(L / "Q.npz"); g["cik"] = ck[g.j]; g["e"] = g.k + off
for h in HOLD: g[f"q{h}"] = z[str(h)]
f = pd.read_parquet(O / "iev.parquet"); f["e"] = f.i + 1; f = f.drop_duplicates(["cik", "e"], keep="last")
m = g.merge(f, on=["cik", "e"], how="left", suffixes=("_l", "")); m["has"] = m.p.notna(); print("lab events", len(g), "found in mine", m.has.mean().round(3))
t = m[(m.q5 >= .9) & (yr[np.minimum(m.e, T - 1)] >= 2013)]; print("lab picks (top 10%, 5 sessions)", len(t), "found", t.has.mean().round(3), "lab gross over IWM", t.a5.mean().round(4), "of found", t.a5[t.has].mean().round(4), "not found", t.a5[~t.has].mean().round(4))
pth = np.array([x if hasattr(x, "__len__") else [np.nan] * 11 for x in t.path]) ; k5 = np.where(t.op == 1, 5, 5); mine = pth[np.arange(len(t)), k5] - 1; d = t.t5.values - mine; ok = np.isfinite(d); print("same-window raw return: lab", np.mean(t.t5.values[ok]).round(4), "mine", np.mean(mine[ok]).round(4), "differ >1%", (abs(d[ok]) > .01).sum(), "of", ok.sum(), "sum of differences", d[ok].sum().round(2))
b = t[ok].assign(d=d[ok], mine=mine[ok]); b = b[abs(b.d) > .01]; b["x"] = abs(b.d); print(b.sort_values("x", ascending=False)[["tk", "d_l" if "d_l" in b else "e", "p_l", "p", "isopen", "op", "src", "t5", "mine", "f"]].head(14).round(3).to_string()); m.to_pickle(O / "cmp.pkl")
