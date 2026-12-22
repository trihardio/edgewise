"""Truncation test: weights computed with later bars removed must equal the full-run weights. Then writes versions.csv."""
import copy
import numpy as np, pandas as pd
import data as D, lib as L

d = L.Data("design")
B3 = {k: v for k, v in L.BLOCKS.items() if k != "FX"}
def book(d):
    R = L.rp(d, B3); s = L.tsmom(d, list(R.columns), [63, 126, 252]).fillna(0)
    return L.hold(L.scale(d, L.hold(R * (.5 + .5 * s), "M").fillna(0)), "M").fillna(0)
W = book(d); rng = np.random.default_rng(1); worst = 0
for i in rng.integers(1500, len(d.days) - 5, 8):
    c = copy.copy(d); c.days = d.days[:i + 1]
    for k in ("adj", "r", "x"):
        setattr(c, k, getattr(d, k).iloc[:i + 1])
    w = book(c)
    worst = max(worst, (w.iloc[:-1] - W.iloc[:i]).abs().max().max())       # last row: the calendar's next day is unknown
print("largest weight gap", worst); assert worst < 1e-9
i = 4000; y = L.pnl(d, W); h = W.shift(2)
t = d.days[i]; hand = float((h.loc[t] * d.x[W.columns].loc[t].fillna(0)).sum())
cost = float((h.loc[t] - h.iloc[i - 1]).abs().sum() * L.COST + max(h.loc[t].abs().sum() - 1, 0) * L.SPREAD / 252)
print("one day by hand", t.date(), round(hand - cost, 8), round(float(y.loc[t]), 8)); assert abs(hand - cost - y.loc[t]) < 1e-12
f = [pd.read_csv(L.HERE / f"versions_{n}.csv").assign(file=n) for n in ("af", "gh", "ij", "plateau", "kl", "kl_books") if (L.HERE / f"versions_{n}.csv").exists()]
v = pd.concat(f, ignore_index=True); v = v[v.name != "C base"]           # same book as "C risk parity x trend tilt"
v.to_csv(L.HERE / "versions.csv", index=False); print(len(v), "versions logged"); print(v.groupby("file").size().to_dict())
