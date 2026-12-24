"""Can the chance beside a pick say more than its grade? A logistic model of "up after costs in 20 sessions" on the scores, the market and the stock's calm, refitted each January on finished results; is 60% told really 60%?
   Compared with the plain grade table (chance.py). -> calib2.csv"""
import sys; sys.argv = ["final.py", "order"]
from final import *
k = np.isfinite(SC["ret"]) & L & np.isfinite(M["f20"]) & (YR >= 2012)[:, None]; ii, jj = np.nonzero(k); y = (M["f20"][k] > 0).astype("float64"); f = M["f20"][k]
raw = dense(pd.read_parquet(D / "ml2_lean.parquet"), "up")[k]; g = lambda q: nz(q)[k].astype("float64"); br = np.repeat(M["breadth"][:, None], N, 1)[k]; x20 = np.repeat(M["x20"][:, None], N, 1)[k]
F = np.column_stack([np.ones(len(y)), raw, np.minimum(CNT[k], 4), nz(NEW)[k] % 1, g(M["v"]), g(SC["ret"]), nz(M["fired"])[k], np.log(np.clip(nz(M["atr"])[k], .003, .2)), nz(br), (nz(br) < .4), nz(x20)]).astype("float64")
C5 = CNT[k]; low = nz(SC["ret"], nan=1.)[k] < .4; G = np.select([C5 >= 4, C5 == 3, C5 >= 1, ~low], [0, 1, 2, 3], 4); yr = YR[ii]; p1 = np.full(len(y), np.nan); p0 = p1.copy()
def logit(X, y, n=12):
    w = np.zeros(X.shape[1])
    for _ in range(n): p = 1 / (1 + np.exp(-X @ w)); H = (X * (p * (1 - p))[:, None]).T @ X + 1e-3 * np.eye(X.shape[1]) * len(y) ** .5; w = w + np.linalg.solve(H, X.T @ (y - p) - 1e-3 * len(y) ** .5 * w)
    return w
for Y in range(2015, 2027):
    a = np.searchsorted(YR, Y) - 22; tr = np.flatnonzero((ii < a) & (ii % 3 == 0)); te = yr == Y; m, s = F[tr].mean(0), F[tr].std(0) + 1e-9; m[0], s[0] = 0, 1; w = logit((F[tr] - m) / s, y[tr]); p1[te] = 1 / (1 + np.exp(-((F[te] - m) / s) @ w))
    for q in range(5): p0[te & (G == q)] = y[tr][G[tr] == q].mean()
t = np.isfinite(p1); b = y[t].mean(); print("stock-days", int(t.sum()), "| error of the told chance (Brier, lower is better): always the average", round(np.mean((b - y[t]) ** 2), 5), "grade table", round(np.mean((p0[t] - y[t]) ** 2), 5), "logistic", round(np.mean((p1[t] - y[t]) ** 2), 5)); rows = []
for lo, hi in ((0, .25), (.25, .3), (.3, .35), (.35, .4), (.4, .45), (.45, .5), (.5, .55), (.55, .6), (.6, .65), (.65, 1)):
    m = t & (p1 >= lo) & (p1 < hi)
    if m.sum() > 200: rows.append(dict(told=f"{100 * lo:.0f}-{100 * hi:.0f}%", n=int(m.sum()), days=len(set(ii[m])), stock_months=len(set(zip(jj[m], MO[ii[m]]))), years=len(set(yr[m])), said=100 * p1[m].mean(), was=100 * y[m].mean(), mean=100 * f[m].mean(), median=100 * np.median(f[m])))
r = pd.DataFrame(rows); r.round(2).to_csv(ME / "calib2.csv", index=False); print(r.round(1).to_string(index=False)); P = np.full(L.shape, np.nan, "float32"); P[k] = p1; d = {}
for n, o in (("three with the highest chance", top(P, L)), ("the new three", top(NEW, L)), ("new three, only those told 50% or more", np.where(np.take_along_axis(nz(P), np.maximum(top(NEW, L), 0), 1) >= .5, top(NEW, L), -1)), ("app", APP)):
    q = np.where((YR >= 2015)[:, None], o, -1)
    for h in (10, 20): z = row(n, q, h, res(APP, M[f"f{h}"])); print(f"{n:40} h{h} picks {z['picks']} up {z['up']:.1f} mean {z['mean']:+.2f} med {z['med']:+.2f} t {z['t']:.1f} over app {z['vs_old']:+.2f} t {z['t_old']:.1f}")
