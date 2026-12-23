"""IDX forced selling: a stock lands on the monitoring board (letter X: call auctions only), funds and retail must get out. Buy d days later, hold h days.
Costs 0.4% round trip plus one tick a side, fills only at a close with an offer present, exits wait for a bid."""
from pathlib import Path; import numpy as np, pandas as pd; D = Path(__file__).parent / "data"
x = pd.read_parquet(D / "idx_rm.parquet"); x["let"] = x.rm.str[18:]
piv = lambda k: x.pivot_table(index="d", columns="s", values=k, aggfunc="first"); C, PR, V, VAL, OF, BI = (piv(k) for k in ("c", "prev", "v", "val", "off", "bid")); L = piv("let"); idx = C.index; n = len(idx)
R = (C / PR - 1).where((PR > 0) & (C > 0)).clip(-.5, .5); G = np.log1p(R.fillna(0)).cumsum().values; mk = R.where(V > 0).mean(axis=1); GM = np.log1p(mk.fillna(0)).cumsum().values
tick = lambda p: np.select([p < 200, p < 500, p < 2000, p < 5000], [1, 2, 5, 10], 25) / p
med = VAL.rolling(20, min_periods=5).median().values; can_b = ((V > 0) & (OF > 0)).values; can_s = ((V > 0) & (BI > 0)).values; c = C.values; r5 = G - np.roll(G, 5, 0)
has = L.map(lambda t: isinstance(t, str) and "X" in t).values; pr = np.vstack([np.zeros((1, has.shape[1]), bool), has[:-1]]); seen = L.notna().values & np.vstack([np.zeros((1, has.shape[1]), bool), L.notna().values[:-1]])
i0, j0 = np.nonzero(seen & has & ~pr); k = idx[i0] >= "2023-06-12"; i0, j0 = i0[k], j0[k]; print("entries", len(i0)); rows = []
for d in (1, 3, 5, 10):
    for h in (5, 10, 20, 40, 60):
        for lo in (0, 2e7, 1e8):
            for fall in (None, -.15):
                for i, j in zip(i0, j0):
                    a = i + d
                    if a >= n - 2 or not can_b[a, j] or not np.nan_to_num(med[a, j]) >= lo or c[a, j] < 20: continue
                    if fall is not None and not (G[a, j] - G[i - 1, j] < fall): continue
                    b = min(a + h, n - 1)
                    while b < n - 1 and not can_s[b, j]: b += 1
                    g = np.exp(G[b, j] - G[a, j]) * (1 - .0025 - tick(c[b, j])) / (1 + .0015 + tick(c[a, j])) - 1; rows.append((d, h, lo, fall or 0, idx[a], g, np.exp(GM[b] - GM[a]) - 1))
r = pd.DataFrame(rows, columns="d h lo fall day g m".split()); r["y"] = r.day.dt.year; out = []
for q, g in r.groupby(["d", "h", "lo", "fall"]):
    z = (g.g).groupby(g.day).mean(); e = (g.g - g.m).groupby(g.day).mean(); out.append((*q, len(g), len(z), 100 * z.mean(), z.mean() / z.std() * len(z) ** .5, 100 * e.mean(), e.mean() / e.std() * len(e) ** .5, 100 * g.g.median(), 100 * (g.g.mean() - np.sort(g.g)[-5:].sum() / len(g)), *[100 * g.g[g.y == y].mean() for y in (2023, 2024, 2025, 2026)]))
o = pd.DataFrame(out, columns="d h lo fall n days net t exc t_exc median no_top5 y23 y24 y25 y26".split()).round(1); pd.set_option("display.width", 200); print(len(o), "versions"); print(o.sort_values("t_exc", ascending=False).head(14).to_string(index=False)); print("share with positive net", (o.net > 0).mean().round(2), "excess", (o.exc > 0).mean().round(2))
