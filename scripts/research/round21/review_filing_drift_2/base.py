"""Round 20's fill with the same repairs, and the size of the gain; the hedge as a level of market exposure."""
from attack import *
z = np.load("data/attack.npz"); eb = np.load(LD / "ev_base.npz"); Lb = {k: eb[k] for k in L}; gb = np.load(LD / "sc_base_full3.npz")["grand"].astype("f8")
u = np.load(UF / "data_live/evt2.npz"); gl = np.load(UF / "data_live/live_grand.npy"); a = u["a"].astype(int); k = np.flatnonzero((a > int(L["a0"].max())) & np.isfinite(gl) & (a + 1 < T)); n = len(k)
A = dict(a=a[k], a0=a[k], j=u["j"][k], mc=u["mc"][k], px=u["px"][k], hs=u["hsc"][k], opn=np.zeros(n, bool), g0=np.ones(n)); Lb = {c: np.r_[Lb[c], A[c]] for c in Lb}; b = go("round 20 fill, same repairs, autumn in", Lb, np.r_[gb, gl[k]])
m = yr >= 2016; r = z["r"]; d = (r - b[0])[m]; print("gain a year", (d.mean() * 25200).round(1), "t", (d.mean() / d.std() * len(d) ** .5).round(2)); mo = pd.Series(d, days[m]).groupby(days[m].astype("datetime64[M]")).sum(); print("months", len(mo), "t of months", (mo.mean() / mo.std() * len(mo) ** .5).round(2), "better", (mo > 0).mean().round(2))
for nm, x in (("plain", r), ("hedged", z["h"])):
    X = np.c_[np.ones(m.sum()), iwm[m], spy[m]]; w, *_ = np.linalg.lstsq(X, x[m] - TB[m], rcond=None); e = x[m] - TB[m] - X @ w; se = np.sqrt(np.diag(np.linalg.inv(X.T @ X)) * e.var()); print(nm, "beta IWM, SPY", w[1:].round(2), "alpha a year", (w[0] * 25200).round(1), "t", (w[0] / se[0]).round(1), "daily corr with the paper book (base)", np.corrcoef(x[m], b[0][m])[0, 1].round(2)); print("   invested", z["inv"][m].mean().round(2))
