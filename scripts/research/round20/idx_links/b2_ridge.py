"""Walk-forward: every January fit how each industry and stock moves in the h sessions AFTER a day of world prices, on earlier years only. Then bucket the predictions."""
from ln import *
import glob
p = load("2005-01-01", ("O", "Cf", "U", "v20", "sec", "X", "tick")); idx, U = p["idx"], p["U"]; T, N = U.shape
W = {}
for f in sorted(glob.glob(str(D / "world/*.parquet"))):
    d = pd.read_parquet(f).set_index("date").adj; d.index = d.index.astype("datetime64[ns]"); d = d[d > 0]; r = np.log(d).diff(); r = r[r.abs() < .5]
    # sum the driver's returns since the last Jakarta session, so holidays on either side are kept
    s = r.cumsum(); s = s.reindex(s.index.union(idx)).ffill(limit=7).reindex(idx).diff(); W[pathlib.Path(f).stem] = s
W = pd.DataFrame(W); Z = (W / W.rolling(120, min_periods=60).std().shift(1)).clip(-4, 4); Z2 = (W.rolling(5).sum().shift(1) / W.rolling(120, min_periods=60).std().shift(1) / 5 ** .5).clip(-4, 4)
Zm = np.hstack([Z.fillna(0).to_numpy("float32"), Z2.fillna(0).to_numpy("float32")]); K = Zm.shape[1]; names = list(Z.columns) + [c + "_5" for c in Z.columns]
C = pd.DataFrame(p["Cf"]); vol = np.clip(C.pct_change().clip(-.35, .35).rolling(120, min_periods=60).std().to_numpy("float32"), .008, .08); sec = p["sec"]; gr = np.array([s if s != "?" else "?" for s in sec]); ug = [g for g in np.unique(gr) if g != "?"]
yrs = range(2010, 2027); out = {}
for h in (1, 3, 5):
    f = fwd(p, h); x = exc(p, np.clip(f, -.5, .6)); y = np.where(U, np.clip(x / vol / h ** .5, -5, 5), np.nan).astype("float32"); P_ = np.full((T, N), np.nan, "float32")
    for Y in yrs:
        a = int(idx.searchsorted(pd.Timestamp(f"{Y}-01-01"))); b = int(idx.searchsorted(pd.Timestamp(f"{Y + 1}-01-01"))); e = a - h - 1          # last label must be known
        Zt = Zm[:e]; Zp = Zm[a:b]
        for g in ug:
            js = np.where(gr == g)[0]; yy = y[:e][:, js]; ok = np.isfinite(yy); cnt = ok.sum(1); m = cnt > 0
            if m.sum() < 500: continue
            gy = np.nansum(np.where(ok, yy, 0), 1)[m] / cnt[m] ** .5; w = cnt[m] ** .5; Zg = Zt[m] * w[:, None] ** 1.0 / 1.0                         # group mean, weighted by its size
            A = Zg.T @ Zg; lam = 600 * w.mean() ** 2; bg = np.linalg.solve(A + lam * np.eye(K), Zg.T @ (gy)); base = Zp @ bg
            for jj, j in enumerate(js):
                o = ok[:, jj]
                if o.sum() < 400: P_[a:b, j] = base; continue
                rs = yy[o, jj] - Zt[o] @ bg; A1 = Zt[o].T @ Zt[o]; P_[a:b, j] = base + Zp @ np.linalg.solve(A1 + 2500 * np.eye(K), Zt[o].T @ rs)
    pr = P_ * vol * h ** .5; np.save(D / f"ridge_h{h}.npy", pr.astype("float32")); liq = U & (p["v20"] >= 2e9); q = np.where(liq, pr, np.nan)
    ic = pd.Series([pd.Series(q[t]).corr(pd.Series(x[t]), method="spearman") if np.isfinite(q[t]).sum() > 30 else np.nan for t in range(T)], idx).dropna(); print(f"h{h} IC {ic.mean():.4f} t(non-overlap) {ic[::h].mean() / ic[::h].std() * len(ic[::h]) ** .5:.1f} by year", (100 * ic.groupby(ic.index.year).mean()).round(1).to_dict())
    cost = .004 + 2 * p["tick"]
    for lo in (.003, .005, .0075, .01, .015):
        s = q > lo; n = s.sum(); 
        if n < 50: continue
        dy = s.any(1); dm = np.array([np.nanmean(np.where(s[t], x[t], np.nan)) for t in np.where(dy)[0]]); ab = np.array([np.nanmean(np.where(s[t], f[t], np.nan)) for t in np.where(dy)[0]]); co = np.array([np.nanmean(np.where(s[t], cost[t], np.nan)) for t in np.where(dy)[0]])
        yr = pd.Series(100 * dm, idx.year[dy]).groupby(level=0).mean().round(2); print(f"  pred>{100 * lo:.2f}% n {n} days {dy.sum()} excess/day {100 * np.nanmean(dm):+.2f}% t {np.nanmean(dm) / np.nanstd(dm) * dy.sum() ** .5:+.1f} abs {100 * np.nanmean(ab):+.2f}% cost {100 * np.nanmean(co):.2f}% |", " ".join(f"{str(k)[2:]}:{v:+.1f}" for k, v in yr.items()), flush=True)
log("b2_ridge", 3, "industry and stock ridge on world moves, 1, 3 and 5 sessions")
