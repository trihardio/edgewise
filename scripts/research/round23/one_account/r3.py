"""3. Weight rules on the same paths: equal risk (now), equal money, by swings, by planned growth, half and half; edges as planned, halved for all, and one book dead at a time."""
import sys, numpy as np, pandas as pd
from sim import *
S = [int(a) for a in sys.argv[1:]] or [1, 2]; F = (1.25, 1.5, 2., 2.5, 3.); T = pd.read_parquet(DT / "plan.parquet").loc[B6]; D = pd.read_parquet(DT / "dense.parquet")[B6]
v = T.vol.to_numpy(); ex = (T["plan"] - np.where(CR, 0, CASH)).to_numpy(); C = D.rolling(5).sum().corr().to_numpy() * .5; np.fill_diagonal(C, 1); cov = C * np.outer(v, v)
cap = np.array([.5, .4, .4])
def fit(w):
    w = np.maximum(w, 0) / np.maximum(w, 0).sum()
    for _ in range(50):
        m = np.array([w[PLACE == q].sum() for q in range(3)]); over = m > cap + 1e-9
        if not over.any(): break
        for q in np.flatnonzero(over): w[PLACE == q] *= cap[q] / m[q]
        free = ~np.isin(PLACE, np.flatnonzero(m >= cap - 1e-9)); w[free] *= 1 + (1 - w.sum()) / w[free].sum()
    return w / w.sum()
kel = np.linalg.solve(cov, ex); WT = {"equal risk (now)": W27 / W27.sum(), "equal money": np.ones(6) / 6, "by swings only": fit(1 / v), "growth, full": fit(kel), "growth, half with equal risk": fit(fit(kel) / 2 + W27 / 2), "by planned gain per swing": fit(ex / v / v), "one third a place, equal inside": np.array([1, 1, 1, 1, 1, 1]) / 6,
    "equal risk, coins 30%": fit(W27 * np.where(CR, .30 / .35, .70 / .65)), "equal risk, coins 50%": fit(W27 * np.where(CR, .5 / .35, .5 / .65)), "equal risk, coins 20%": np.where(CR, W27 * .2 / .35, W27 * .8 / .649), "equal risk, coins 10%": np.where(CR, W27 * .1 / .35, W27 * .9 / .649)}
for n, w in WT.items(): print(f"{n:34}", np.round(w, 2))
E = {"plan": None, "all halved": [.5] * 6, **{f"{b} dead": [0 if c == b else 1 for c in B6] for b in B6}, **{f"{b} half": [.5 if c == b else 1 for c in B6] for b in B6}}
o = []
for s in S:
    for e, k in E.items():
        X, hit, out, _ = paths(s, 3000, edge=k)
        for n, w in WT.items():
            for f in (F if e in ("plan", "all halved") else (2.,)): W, p = run(X, w, L(f), hit, out); o.append(dict(seed=s, edge=e, rule=n, f=f, **score(W)))
d = pd.DataFrame(o); d.to_csv(H / "data/r3.csv", index=False); a = d[d.edge.isin(["plan", "all halved"])]
for e in ("plan", "all halved"):
    q = a[a.edge == e]; z = q[q.f == 2].groupby("rule", sort=False)[["yr", "log", "dd", "bad", "half"]].mean(); g = q.groupby(["rule", "f"])[["bad", "log"]].mean(); z["log_at35"] = {n: np.interp(35, g.loc[n].bad, g.loc[n].log, left=np.nan, right=np.nan) for n in z.index}; print(e); print(z.round(2).to_string())
print("2x: planned a year when one book dies, minus plan"); q = d[d.f == 2].groupby(["rule", "edge"], sort=False)[["log", "bad"]].mean().unstack("edge"); print(q["log"].round(1).to_string())
