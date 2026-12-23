"""After a market-wide up spike: strongest fifth of the hour against the weakest, half the account each side. Same clock and costs as the thrust book."""
from tlib import *
from itertools import product
R3 = rk(np.where(ok, A[:, :, 3], np.nan)); f3 = rk(np.where(ok, A[:, :, 2], np.nan)); SC = dict(hour=R1, hour_small=rk(R1 + R2), hour_fund=rk(R1 + f3), hour_small_fund=rk(R1 + R2 + f3), small=R2)
def ls(k, H, sc, q_=.2, cost=1., E=None, sign=1, trades=False):
    E = np.flatnonzero(G[:, 4] >= k) if E is None else E; eq = np.ones(C.T + 200); cur = np.zeros(C.N); lvl, t_end, out = 1., -1, []; c = CO * cost; s_ = SC[sc] if isinstance(sc, str) else sc
    for n, e in enumerate(E):
        t = q[e] + 1
        if t >= C.T: continue
        a_, b_ = s_[e] > 1 - q_, s_[e] <= q_
        if a_.sum() < 4 or b_.sum() < 4: continue
        if t > t_end: cur[:] = 0
        x = np.zeros(80); x[a_] = .5 / a_.sum(); x[b_] = -.5 / b_.sum(); x *= sign; v = x != 0; w = np.zeros(C.N); w[I[e, v]] = x[v]; fee = (np.abs(w - cur) * c).sum()
        nx = q[E[n + 1]] + 1 if n + 1 < len(E) else 10 ** 9; h = min(H, max(nx - t, 1), C.T - t); p = 1 + (X[e, v, :h + 1] * x[v][:, None]).sum(0); a = lvl * (1 - fee) * p; W = np.zeros(C.N); W[I[e, v]] = x[v] * (1 + X[e, v, h]) / p[h]
        if h == H or t + h >= C.T: a[h] *= 1 - (np.abs(W) * c).sum(); W[:] = 0
        eq[t:t + h + 1] = a; eq[t + h + 1:] = a[h]; l0, lvl, cur, t_end = lvl, a[h], W, t + h; out.append((q[e], h, lvl / l0 - 1))
    d = eq[0:C.T + 1:24]; x = pd.Series(d[1:] / d[:-1] - 1, DAY[:len(d) - 1]); return (x, pd.DataFrame(out, columns=["t", "h", "r"])) if trades else x
if __name__ == "__main__":
    V = {}
    for k, H, sc in product((2, 2.5, 3), (24, 48, 72, 120), SC): V[k, H, sc] = ls(k, H, sc)["2020-02":]; log("surge_ls", f"{k} {H} {sc}", V[k, H, sc], quiet=not (sc in ("hour", "hour_small") and k < 3))
    Y = pd.DataFrame(V); Y.columns = [" ".join(map(str, c)) for c in V]; Y.to_parquet(D / "ls1.parquet"); s = pd.DataFrame({c: stat(Y[c]) for c in Y}).T; s["sc"] = [c.split()[2] for c in Y]; print(s.groupby("sc")[["yr", "sr", "dd"]].mean().round(2).to_string()); s["H"] = [int(c.split()[1]) for c in Y]; print(s.groupby("H")[["yr", "sr", "dd"]].mean().round(2).to_string())
    g = pd.DataFrame({k_: ls(*k_, cost=0)["2020-02":] for k_ in ((2.5, 72, "hour"), (2.5, 72, "hour_small"))}); print("no cost", {c: {a: round(float(b), 2) for a, b in stat(g[c]).items()} for c in g})
