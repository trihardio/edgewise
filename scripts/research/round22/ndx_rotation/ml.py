"""Walk-forward ridge on Nasdaq-100 members only, all facts of feat.py and feat2.py as ranks, sampled every second session, refit each January on windows that have closed. -> data/ml.npz (days x companies)"""
from sim import *
g = np.load(D / "feat2.npz"); names = [(f, str(k)) for k in f["names"]] + [(g, str(k)) for k in g["names"]]; names = [n for n in names if n[1] not in ("tenure", "lage", "f_late", "i_buyv")]
a0 = 126; X = np.stack([rk(s[k].astype("f8"))[a0:].astype("f4") for s, k in names], -1); print("facts", X.shape, round(X.nbytes / 1e6), "MB", flush=True); L = np.cumsum(np.log1p(R), 0); LQ = np.cumsum(np.log1p(qqq)); beta = np.nan_to_num(np.clip(F("beta"), .3, 2.5), nan=1.); iv = np.maximum(np.nan_to_num(F("ivol63"), nan=.02), .004); MM = M[a0:]; days_ix = np.arange(a0, T)
def target(H, resid):
    y = np.full((T, K), np.nan); a = L[H + 1:] - L[1:T - H]; b = (LQ[H + 1:] - LQ[1:T - H])[:, None]; y[:T - H - 1] = (a - beta[:T - H - 1] * b) / iv[:T - H - 1] if resid else a; y = np.where(M, y, np.nan); r = pd.DataFrame(y).rank(axis=1); return (2 * (r.values - .5) / r.notna().sum(axis=1).values[:, None] - 1)[a0:]
def icw(P, Y, a, b, step=5):
    s = np.flatnonzero((yr[days_ix] >= a) & (yr[days_ix] <= b))[::step]; v = [pd.Series(P[t][MM[t]]).corr(pd.Series(Y[t][MM[t]]), method="spearman") for t in s]; v = np.array(v, float); v = v[np.isfinite(v)]; return round(1000 * v.mean(), 1), round(v.mean() / v.std() * len(v) ** .5, 1)
def walk(H, resid, lam, first=2013, cols=None):
    Y = target(H, resid); P = np.full(Y.shape, np.nan, "f4"); C = slice(None) if cols is None else cols; A = B = None; done = 0; W = []
    for y in range(first, 2027):
        s = np.searchsorted(yr[days_ix], y); n = s - H - 1; t = np.arange(done, n, 2); m = MM[t] & np.isfinite(Y[t]); x = X[t][m][:, C].astype("f8"); A = (0 if A is None else A) + x.T @ x; B = (0 if B is None else B) + x.T @ Y[t][m]; done = n + (n - done) % 2; w = np.linalg.solve(A + lam * len(names) * np.eye(len(A)), B); W.append(w); e = np.searchsorted(yr[days_ix], y + 1); P[s:e] = X[s:e][:, :, C] @ w
    return P, W
if __name__ == "__main__":
    out = {}; Y5, Y21 = target(5, False), target(21, False)
    for H in (5, 21, 63):
        for resid in (False, True):
            for lam in (10, 100, 1000):
                P, W = walk(H, resid, lam); ful = np.full((T, K), np.nan, "f4"); ful[a0:] = P; out[f"h{H}_{'res' if resid else 'raw'}_l{lam}"] = ful
                s = stats(run(ful, 10, 21, keep=20, offs=range(0, 21, 4), start=2013), *span(2013, 2026)); print(f"H{H} resid{int(resid)} lam{lam}", "IC5", icw(P, Y5, 2013, 2019), icw(P, Y5, 2020, 2026), "IC21", icw(P, Y21, 2013, 2019, 21), icw(P, Y21, 2020, 2026, 21), "top10 monthly:", {k: round(v, 2) for k, v in s.items() if k in ("cagr", "sh", "alpha", "t", "over")}, "|w|", [names[i][1] for i in np.argsort(-np.abs(W[-1]))[:6]], flush=True)
    np.savez(D / "ml.npz", **out); log("ridge on members only", 18, "3 horizons x raw or index-adjusted target x 3 penalties, refit yearly", "see NOTES")
