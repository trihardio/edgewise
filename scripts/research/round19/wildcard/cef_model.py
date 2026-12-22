"""Walk-forward forecast of a fund's return over the average fund, and its trading cost. Saves data/cef_pred.pkl.
Facts at close t (NAV of t is out that evening). Target: excess return from the open of t+1 (O) or the close of t+1 (C) through the close of t+1+H."""
from cef_map import *
hl = np.log(X["C"]).where(X["C"] > 0); 
def spread():
    """Abdi and Ranaldo (2017) effective spread from close, high, low, two-day version, 250-day mean; floor one cent."""
    H = pd.DataFrame({s: pd.read_parquet(yh.H / f"cef/{s}.parquet", columns=["high", "low"]).pipe(lambda d: (np.log(d.high.clip(lower=.01)) + np.log(d.low.clip(lower=.01))) / 2) for s in C.columns}).reindex(C.index); c = np.log(C)
    s2 = (4 * (c - H) * (c - H.shift(-1))).shift(1); return np.sqrt(s2.rolling(250, min_periods=120).mean().clip(lower=0)).clip(lower=.01 / C, upper=.02)
def peers(M, NR):
    """Mean of M over each fund's 10 closest funds by NAV return in the past 500 days, refreshed each January and July."""
    out = pd.DataFrame(np.nan, M.index, M.columns); per = M.index.to_period("Q").asfreq("Q"); 
    for p in per.unique():
        b = np.where(per == p)[0]; a = b[0]
        if a < 260: continue
        w = NR.iloc[max(0, a - 500):a]; g = w.columns[w.notna().sum() > 200]; k = w[g].rolling(3).sum().corr().to_numpy(copy=True); np.fill_diagonal(k, -9); top = np.argsort(-np.nan_to_num(k, nan=-9), 1)[:, :10]; m = M.iloc[b][g].to_numpy(); out.iloc[b, M.columns.get_indexer(g)] = np.nanmean(m[:, top], 2)
    return out
if __name__ == "__main__":
    nr = na.pct_change(fill_method=None).clip(-.2, .2); pq = peers(q, nr); rq = q - pq; Fx = {k: F[k] for k in ("z60", "z250", "dev60", "dev250", "disc", "chg1", "chg5", "rev5", "navmom")}
    Fx["pdev20"] = rq.rolling(20, min_periods=12).mean() - rq; Fx["pdev60"] = rq.rolling(60, min_periods=36).mean() - rq; Fx["pdev250"] = rq.rolling(250, min_periods=150).mean() - rq; Fx["plev"] = -rq
    Fx["nav5"] = na.pct_change(5, fill_method=None); Fx["vsp"] = np.log((C * V).rolling(5).mean() / usd); Fx["vol"] = r.rolling(60).std(); Fx["off_high"] = A / A.rolling(250, min_periods=120).max() - 1; dec = C.index.month == 12; Fx["dec_high"] = Fx["off_high"].mul(dec, axis=0)
    ro = (A / (O * A / C) - 1).clip(-.2, .2); Y = {}
    for H in (5, 10):
        s = r.rolling(H).sum().shift(-1 - H); Y[f"C{H}"] = s; Y[f"O{H}"] = s + ro.shift(-1)
    Y = {k: v.where(ok).sub(v.where(ok).mean(axis=1), axis=0) for k, v in Y.items()}; st = lambda f: f.where(ok).rank(axis=1, pct=True) - .5; lin = {}
    cs = {k: st(v) for k, v in Fx.items()}; raw = {k: Fx[k].where(ok).sub(Fx[k].where(ok).mean(axis=1), axis=0).clip(-.15, .15) for k in ("dev60", "dev250", "pdev20", "pdev60", "pdev250", "disc", "plev", "chg1", "chg5")}
    L = pd.concat({**{"r_" + k: v.stack() for k, v in cs.items()}, **{"x_" + k: v.stack() for k, v in raw.items()}, **{k: v.stack() for k, v in Y.items()}}, axis=1); L = L[L.r_dev60.notna()]; L.index.names = ["d", "s"]; feat = [c for c in L if c[:2] in ("r_", "x_")]
    L[feat] = L[feat].fillna(0).astype("float32"); d = L.index.get_level_values(0); P = pd.DataFrame(index=L.index); Q = L[feat].to_numpy()
    for y in range(2003, 2027):
        te = d.year == y; tr = d < pd.Timestamp(y, 1, 1) - pd.Timedelta(days=20)
        for t in Y:
            g = tr & L[t].notna().to_numpy(); xm, sd = Q[g].mean(0), Q[g].std(0) + 1e-9; Z1 = (Q[g] - xm) / sd; yy = L[t].to_numpy()[g].clip(-.1, .1); w = np.linalg.solve(Z1.T @ Z1 + 1e-2 * g.sum() * np.eye(len(feat)), Z1.T @ yy); P.loc[te, t] = ((Q[te] - xm) / sd) @ w
    import scipy.stats as ss
    for t in Y: print(t, "rank correlation by year", {y: round(float(P[t][d.year == y].groupby(level=0).rank().corr(L[t][d.year == y].groupby(level=0).rank())), 3) for y in range(2003, 2027, 2)}, "top decile", round(100 * float(L[t][P[t].groupby(level=0).rank(pct=True) > .9].mean()), 3))
    sp = spread(); print("spread est. % by year", (100 * sp.where(ok).median(axis=1)).groupby(C.index.year).median().round(3).to_dict(), "one cent %", (100 * (.01 / C).where(ok).median(axis=1)).groupby(C.index.year).median().round(3).iloc[-1])
    pd.to_pickle(dict(P={t: P[t].unstack().reindex(index=C.index, columns=C.columns) for t in Y}, sp=sp, w=dict(zip(feat, w.round(5)))), yh.H / "cef_pred.pkl"); print({k: v for k, v in sorted(dict(zip(feat, (w * 1e4).round(1))).items(), key=lambda z: -abs(z[1]))[:12]})
