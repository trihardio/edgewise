"""Which way of teaching the wide model ranks Nasdaq-100 members best: training floor, horizon, penalty, accounts or prices alone. Rank correlation with the next 1 and 3 months. -> data/wide2.npz"""
from sim import *
R2 = D.parents[2]; r = np.load(R2 / "round20/us_fundamentals/data/rows.npz"); mc0 = r["mc"]; big = mc0 >= 2e9; mi, j, mc = r["mi"][big], r["j"][big], mc0[big]; X = r["X"][big].astype("f4"); nm = r["names"].astype(str); Y = {h: r[f"y{h}"][big] for h in (1, 3, 6, 12)}; tt = np.load(R2 / "round20/us_fundamentals/data/base.npz")["t"]
st = np.r_[np.flatnonzero(np.r_[True, mi[1:] != mi[:-1]]), len(mi)]
for a, e in zip(st[:-1], st[1:]):
    x = pd.DataFrame(X[a:e]).where(lambda d: d != 0); q = x.rank(); X[a:e] = np.nan_to_num((2 * (q - .5) / q.max() - 1).values)
    for h in Y: v = pd.Series(Y[h][a:e]); Y[h][a:e] = (2 * (v.rank() - .5) / max(v.notna().sum(), 1) - 1).values
my = yr[tt[mi]]; pos = {c: k for k, c in enumerate(z["j"]) if c >= 0}; col = np.array([pos.get(c, -1) for c in j]); mem = (col >= 0) & M[tt[mi], np.maximum(col, 0)]; months = np.unique(mi); ix = [np.flatnonzero((mi == m) & mem) for m in months]; price = np.array([k.startswith("m_") for k in nm]); L = np.cumsum(np.log1p(R), 0); out = {}
def ic(P, h, a, b): v = np.array([pd.Series(P[i]).corr(pd.Series(Y[h][i]), method="spearman") for m, i in zip(months, ix) if a <= yr[tt[m]] <= b and m < len(tt) - 1 - h]); return round(1000 * np.nanmean(v)), round(np.nanmean(v) / np.nanstd(v) * (len(v) / h) ** .5, 1)
for floor in (2e9, 1e10):
    u = mc >= floor
    for h in (3, 6, 12):
        for cn, cols in (("all", np.ones(len(nm), bool)), ("accounts", ~price)):
            acc = {}; done = 0
            for y in range(2013, 2027):
                n = mi[my == y].min() - h; t = u & (mi < n) & (mi >= done) & np.isfinite(Y[h]); x = X[t][:, cols].astype("f8"); acc["A"] = acc.get("A", 0) + x.T @ x; acc["B"] = acc.get("B", 0) + x.T @ Y[h][t]; done = n; te = np.flatnonzero(my == y)
                for lam in (3e3, 3e4): P = acc.setdefault(lam, np.full(len(mi), np.nan)); P[te] = X[te][:, cols] @ np.linalg.solve(acc["A"] + lam * np.eye(cols.sum()), acc["B"])
            for lam in (3e3, 3e4):
                P = acc[lam]; print(f"floor {floor/1e9:.0f}bn h{h} {cn} lam {lam:.0f}", "next month", ic(P, 1, 2013, 2019), ic(P, 1, 2020, 2026), "next 3 months", ic(P, 3, 2013, 2019), ic(P, 3, 2020, 2026), flush=True)
                S = np.full((T, K), np.nan); ok = mem & np.isfinite(P); S[tt[mi[ok]], col[ok]] = P[ok]; out[f"f{floor/1e9:.0f}_h{h}_{cn}_{lam:.0f}"] = pd.DataFrame(S).ffill(limit=25).values.astype("f4")
np.savez(D / "wide2.npz", **out); log("wide ridge, training choices", 24, "2 floors x 3 horizons x 2 fact sets x 2 penalties", "see NOTES")
