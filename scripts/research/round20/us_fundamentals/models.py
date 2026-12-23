"""Fit and save the 12 models behind `grand` (windows 10, 21, 42 x all facts / accounts only x trees / ridge) for a trading year: models.py 2026 2027 -> data/model_<year>.pkl"""
from evm2 import *
import pickle
def fit_year(yy):
    f = np.searchsorted(yr, yy) if yy <= yr[-1] else T; o = {}
    for H in (10, 21, 42):
        y = np.clip(e[f"y{H}"], -.9, 2); qn = a // 63; mu, sd = (pd.Series(y).groupby(qn).transform(g).values for g in ("mean", "std")); t = np.clip((y - mu) / sd, -3, 4)
        for fs in ("all", "acct"):
            k = cc(fs); tr = np.flatnonzero((a + 1 + H < f) & np.isfinite(t)); B, E = gbm.bins(X[tr][:, k]); A = np.where(B > 0, (B.astype("f4") - 16) / 16, 0).T; G = A.T @ A / len(tr); w = np.linalg.solve(G + .1 * np.eye(len(k)) * np.trace(G) / len(k), A.T @ t[tr] / len(tr)); del A
            o[H, fs] = dict(cols=[str(nm[q]) for q in k], edges=E, ridge=w, trees=[gbm.fit(B, t[tr].astype("f4"), seed=z) for z in (1, 2, 3)]); print(yy, H, fs, len(tr), flush=True)
    return o
def apply(o, X, names):
    """raw scores (12 x events) of a saved year"""
    ix = {str(n): q for q, n in enumerate(names)}; out = {}
    for (H, fs), m in o.items(): b = gbm.bins(X[:, [ix[n] for n in m["cols"]]], m["edges"])[0]; out[H, fs, "gbm"] = np.mean([gbm.predict(b, t) for t in m["trees"]], 0); out[H, fs, "ridge"] = np.where(b > 0, (b.astype("f4") - 16) / 16, 0).T @ m["ridge"]
    return out
if __name__ == "__main__":
    for yy in map(int, sys.argv[1:]): pickle.dump(fit_year(yy), open(ME / f"data/model_{yy}.pkl", "wb"))
