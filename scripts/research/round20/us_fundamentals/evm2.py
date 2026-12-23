"""Scores for the rolling choice: windows 10, 21, 42 x (all facts, accounts only, small companies only) with three seeds, and a ridge on ranked facts. evm2.py <H> -> data/evm2_<H>.npz"""
from evm import *
e = np.load(D / "evt2.npz"); X, nm = e["X"], e["names"]
def cc(fs): return [q for q, n in enumerate(nm) if fs != "acct" or n[:2] in ("f_", "v_") or n == "m_mc"]
def score2(H, fs, seeds=3, kind="gbm"):
    y = np.clip(e[f"y{H}"], -.9, 2); k = cc(fs); p = np.full(len(a), np.nan, "f4"); qn = a // 63; mu, sd = (pd.Series(y).groupby(qn).transform(f).values for f in ("mean", "std")); t = np.clip((y - mu) / sd, -3, 4); use = mc < 2e9 if fs == "small" else np.ones(len(a), bool)
    for yy in range(y0, 2027):
        te = np.flatnonzero((Y == yy) & use); f = np.searchsorted(yr, yy); tr = np.flatnonzero((a + 1 + H < f) & np.isfinite(t) & use); B, E = gbm.bins(X[tr][:, k]); bt = gbm.bins(X[te][:, k], E)[0]
        if kind == "gbm": p[te] = np.mean([gbm.predict(bt, gbm.fit(B, t[tr].astype("f4"), seed=z)) for z in range(1, seeds + 1)], 0)
        else:
            z = lambda b_: np.where(b_ > 0, (b_.astype("f4") - 16) / 16, 0).T; A = z(B); G = A.T @ A / len(tr); w = np.linalg.solve(G + .1 * np.eye(len(k)) * np.trace(G) / len(k), A.T @ t[tr] / len(tr)); p[te] = z(bt) @ w
    return p
if __name__ == "__main__":
    H = int(sys.argv[1]); out = {}
    for fs in ("all", "acct", "small"):
        for kd in ("ridge", "gbm"):
            p = score2(H, fs, kind=kd); r = rel(p); out[f"{fs}_{kd}"] = r
            for bn, lo, hi in (("50-300m", 5e7, 3e8), ("300m-2b", 3e8, 2e9)): show(f"{fs} {kd} H{H} {bn}", r, H if H in (21,) else 21, lo, hi)
            np.savez(D / f"evm2_{H}.npz", **out)
