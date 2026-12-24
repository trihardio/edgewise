"""Walk-forward models of what a report does (every year fitted on earlier years only). m1.py <y>: y as in f2.py. Two models: trees (round 20's gbm) and a ridge on ranks; score = mean of their ranks.
Embargo: training events end so that their outcome window is over before the year starts. -> data/m1_<y>.npz"""
from lab import *
sys.path.insert(0, str(D.parents[2] / "round20/us_text")); import gbm
y = sys.argv[1]; z_ = np.load(D / f"f2_{y}.npz"); S, nm, Y, t, q = (z_[k] for k in ("S", "nm", "Y", "t", "q")); h = {"x": 0, "n": int(y[1:]) + 1}[y[0]]
F = pd.read_parquet(D / "feat2.parquet"); F = F[(F.mc >= 2e9) & (F.dv.fillna(2e7) >= 1e7) & (F.p >= 3) & F.prt & (F.y >= 2010)].reset_index(drop=True); assert (F.rd.values == t).all()
s = F.sd.values.clip(.008); tgt = np.clip(Y / s / np.sqrt(max(h, 9) if h else 9), -3, 3); Yr = yr[t]; ok = np.isfinite(tgt); G = np.full(len(Y), np.nan); RR = G.copy(); Z = np.nan_to_num(S - .5); Z = np.hstack([Z, Z ** 2 - .08]).astype("f4")
for yy in range(2013, 2027):
    t0 = np.searchsorted(yr, yy); tr = ok & (t + h + 1 < t0) & (yr[t] >= 2011); te = np.flatnonzero(Yr == yy); m = tgt[tr].mean(); yt = (tgt - m)[tr].astype("f4")
    B, E = gbm.bins(S[tr]); Bt, _ = gbm.bins(S[te], E); p = np.zeros(len(te))
    for seed in range(4): f = gbm.fit(B, yt, ntree=120, depth=3, lr=.04, lam=300., minleaf=300, col=.3, row=.5, seed=seed + 1); p += gbm.predict(Bt, f)
    G[te] = p / 4; X = Z[tr]; b = np.linalg.solve(X.T @ X + 3000 * np.eye(X.shape[1]), X.T @ yt); RR[te] = Z[te] @ b
np.savez(D / f"m1_{y}.npz", g=G, r=RR, Y=Y, t=t, q=q)
def rk(x): return pd.Series(x).groupby(Yr).rank(pct=True).values
sc = {"trees": G, "ridge": RR, "both": rk(G) + rk(RR)}; v = np.isfinite(G) & ok
for lab, x in sc.items():
    print(lab)
    for un, u in (("all", v), ("nas", v & F.nas.values), ("nyse", v & ~F.nas.values), ("mem", v & F.mem.values), ("10bn+", v & (F.mc.values >= 1e10))):
        r = pd.Series(np.where(u, x, np.nan)).groupby(Yr).rank(pct=True).values; a = 100 * np.array([Y[u & (r > lo) & (r <= hi)].mean() for lo, hi in ((0, .05), (.05, .1), (.1, .2), (.2, .4), (.4, .6), (.6, .8), (.8, .9), (.9, .95), (.95, 1))]); tp, lo_ = tstat(Y[u & (r > .9)], t[u & (r > .9)] // max(h, 1)), tstat(Y[u & (r <= .1)], t[u & (r <= .1)] // max(h, 1)); ic = np.mean([np.corrcoef(pd.Series(x[w]).rank(), pd.Series(Y[w]).rank())[0, 1] for yy in range(2013, 2027) if (w := u & (Yr == yy)).sum() > 50])
        print(f"{un:5s} n {u.sum():6d} IC {ic:+.3f} top10 {100 * tp[0]:+.2f}({tp[1]:.1f}) low10 {100 * lo_[0]:+.2f}({lo_[1]:.1f}) |", " ".join("%+.2f" % w for w in a))
r = pd.Series(np.where(v, sc["both"], np.nan)).groupby(Yr).rank(pct=True).values; print("both, top10-low10 by year", " ".join(f"{yy}:{100 * (Y[(Yr == yy) & v & (r > .9)].mean() - Y[(Yr == yy) & v & (r <= .1)].mean()):+.2f}" for yy in range(2013, 2027)))
