"""Rank the Nasdaq-100 with a model taught on every US company over $5bn (month-ends, 99 facts, as first filed). Ridge, refit each January on closed windows only. -> data/wide.npz scores (days x companies), carried forward to the next month-end"""
from sim import *
R2 = D.parents[2]; r = np.load(R2 / "round20/us_fundamentals/data/rows.npz"); mc = r["mc"]; big = mc >= 5e9; mi, j, X, nm = r["mi"][big], r["j"][big], r["X"][big].astype("f4"), r["names"]; Y = {h: r[f"y{h}"][big] for h in (1, 3, 6)}; tt = np.load(R2 / "round20/us_fundamentals/data/base.npz")["t"]; print(X.shape, "rows a month", len(mi) // len(np.unique(mi)))
st = np.r_[np.flatnonzero(np.r_[True, mi[1:] != mi[:-1]]), len(mi)]
for a, e in zip(st[:-1], st[1:]):          # re-rank inside the large companies
    x = pd.DataFrame(X[a:e]).where(lambda d: d != 0); q = x.rank(); X[a:e] = np.nan_to_num((2 * (q - .5) / q.max() - 1).values)
    for h in Y: v = pd.Series(Y[h][a:e]); Y[h][a:e] = (2 * (v.rank() - .5) / max(v.notna().sum(), 1) - 1).values
my = yr[tt[mi]]; pos = {c: k for k, c in enumerate(z["j"]) if c >= 0}; col = np.array([pos.get(c, -1) for c in j]); mem = (col >= 0) & M[tt[mi], np.maximum(col, 0)]; print("member rows a month", mem.sum() / len(np.unique(mi)))
out = {}
for h in (1, 3, 6):
    for lam in (300, 3000):
        P = np.full(len(mi), np.nan)
        for y in range(2013, 2027):
            tr = (my < y) & (mi < mi[my == y].min() - h) & np.isfinite(Y[h]); A = X[tr].astype("f8"); w = np.linalg.solve(A.T @ A + lam * np.eye(A.shape[1]), A.T @ Y[h][tr]); te = my == y; P[te] = X[te] @ w
        ics = {}; g = [m for m in np.unique(mi) if yr[tt[m]] >= 2013 and m < len(tt) - 2]
        for lab, u in (("wide", np.ones(len(mi), bool)), ("ndx", mem)): v = [pd.Series(P[(mi == m) & u]).corr(pd.Series(Y[1][(mi == m) & u]), method="spearman") for m in g]; ics[lab] = (round(np.nanmean(v), 3), round(np.nanmean(v) / np.nanstd(v) * len(v) ** .5, 1))
        S = np.full((T, K), np.nan); ok = mem & np.isfinite(P); S[tt[mi[ok]], col[ok]] = P[ok]; S = pd.DataFrame(S).ffill(limit=25).values; print("h", h, "lam", lam, "IC", ics, "top facts now", [str(nm[q]) for q in np.argsort(-np.abs(w))[:8]], flush=True); out[f"h{h}_l{lam}"] = S.astype("f4")
        show(f"  ridge h{h} l{lam}", run(S, 10, 21, keep=20, offs=range(0, 21, 4), start=2013), a=2013)
np.savez(D / "wide.npz", **out); show("QQQ from 2013", qqq, a=2013); log("ridge on all $5bn+ companies, traded inside the Nasdaq-100", 6, "3 horizons x 2 penalties", "see NOTES")
