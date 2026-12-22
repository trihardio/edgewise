"""Trend State Book under stress: Rp 5 bn floor, halves of the stock list, bigger account, best trades removed, entry one session late."""
from idx_state import *
P = {int(k): v for k, v in json.load(open(HERE / "data/state_picks.json")).items()}; ys = range(2008, 2027); use = sorted(set(sum(P.values(), []))); al = pools["state"].copy(); v20 = Z["val20"][E[:, 0], E[:, 1]]; S0 = "2003-01-01"
for n, m in (("Rp 5 bn+ a day", v20 >= 5e9), ("half 0 of stocks", E[:, 1] % 2 == 0), ("half 1 of stocks", E[:, 1] % 2 == 1)): pools["state"] = m; r = join(grid("state", cols=use), P, ys); print(f"{n:18s} {fmt(r)} | {yr(r)}", flush=True)
pools["state"] = al; r = join(grid("state", cols=use, cap=2e9), P, ys); print("Rp 10 bn account  ", fmt(r))
a = P[2026][1].split("|"); q0, out = B.run(al, a[0], int(a[1]), a[2], a[3], cap=2e7, tv=float(a[4]), trades=True); x = B.q["X_" + a[0]][out]; o = np.argsort(-x[:, 2]); print(a, "alone", fmt(q0["2008":]), "trades", len(out), "win", round((x[:, 2] > 0).mean(), 2), "mean", round(100 * x[:, 2].mean(), 1), "% meanR", round(x[:, 3].mean(), 2), "top 10 trades' share of summed return", round(x[o[:10], 2].sum() / x[:, 2].sum(), 2), "bars held", round(float((x[:, 1] - x[:, 0]).mean())))
bs = [Z["sym"][E[out[i], 1]] for i in o[:10]]; print("best", bs)
ban = np.isin(Z["sym"][E[:, 1]], list(set(bs))); pools["state"] = ~ban; r = join(grid("state", cols=use), P, ys); print("without those 10 stocks", fmt(r))
I = ind(Z); pools["state"] = al
for v, a in X.items():
    Q = np.full((len(E), 4), np.nan)
    for i, (t, j) in enumerate(E):
        w = trade(Z, I, t, j, *a, stop=3., delay=1)
        if w: Q[i] = w
    B.q["X_" + v] = Q
r = join(grid("state", cols=use), P, ys); print("one session late  ", fmt(r))
