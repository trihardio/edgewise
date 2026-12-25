"""9. Rules that look at the account's own fall, on long unbroken stretches: the real order of the days 2016 to 2026 is kept (block bootstrap breaks it every 42 days), only the coin, IDX and US lines are shifted against each other by random amounts. Means set to the plan, to half of it, and to nothing over cash. No crash days or failing exchanges are added, then with them."""
import sys, numpy as np, pandas as pd
from sim import *
from r4 import once, hyst, dd, vol, A
N = 1500; rng = np.random.default_rng(5); D = pd.read_parquet(DT / "dense.parquet")[B6]; T = pd.read_parquet(DT / "plan.parquet").loc[B6]; x = D.to_numpy(np.float32); x = x - x.mean(0); n = len(x); c0 = np.where(CR, 0, CASH); days = 1095; s0 = rng.integers(0, n, (N, 3))
def X(e, sure=False):
    mu = c0 + (T["plan"].to_numpy() - c0) * e; C = np.where(PLACE[:, None] == PLACE, .8, .3); np.fill_diagonal(C, 1.); z = np.random.default_rng(6).standard_normal((N, 6)) @ np.linalg.cholesky(C).T * (T["vol"] / np.sqrt(T["years"] + 2)).to_numpy()
    o = np.empty((N, days, 6), np.float32); i = (s0[:, :, None] + np.arange(days)) % n
    for b in range(6): o[:, :, b] = x[i[:, PLACE[b]], b] + ((mu[b] + z[:, b] * (not sure)) / 365)[:, None]
    return o
r2 = np.random.default_rng(8); HIT = r2.random((N, days)) < .1 / 365; OUT = np.where(r2.random((N, 2)) < 1 - .985 ** 3, r2.integers(0, days, (N, 2)), days + 1)
RU = {"none": {}, "no evening-out": dict(inside=0, across=0), "band 20% weekly": dict(inside=0, across=0, band=.2), "band 50% weekly": dict(inside=0, across=0, band=.5), "cut to half at -15%, back at -8%": dict(scale=lambda: hyst(.15, .08, .5)), "cut to a quarter at -20%, back at -10%": dict(scale=lambda: hyst(.20, .10, .25)), "size shrinks with the fall": dict(scale=lambda: (lambda t, W: np.clip(1 - 2 * dd(t, W), .3, 1))), "swings, 60 days, at most 1x": dict(scale=lambda: (lambda t, W: np.clip(A / vol(t, W, 60), .3, 1)))}
o = []
for c, e, crash, sure in (("plan, sure means", 1., False, True), ("plan", 1., False, False), ("plan, crashes too", 1., True, False), ("half, crashes too", .5, True, False)):
    Z = X(e, sure)
    for r, k in RU.items():
        for f in (1.5, 2., 2.5, 3., 3.5): W, p = run(Z, W27, L(f), HIT if crash else None, OUT if crash else None, **{a: once(b()) if a == "scale" else b for a, b in k.items()}); o.append(dict(case=c, rule=r, f=f, **score(W)))
d = pd.DataFrame(o); d.to_csv(H / "data/r9.csv", index=False)
for c, q in d.groupby("case", sort=False):
    b0 = q[(q.rule == "none") & (q.f == 2)].bad.iloc[0]; z = q[q.f == 2].set_index("rule")[["yr", "log", "dd", "bad", "half"]]; z["log at the same bad case"] = {r: np.interp(b0, g.bad, g.log) for r, g in q.groupby("rule")}; print(c, "| bad case of the plain account at 2x:", round(b0, 1)); print(z.round(2).to_string())
