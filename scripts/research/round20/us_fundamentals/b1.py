"""Bands x windows x N with the ridge ranking (fast): is there a long side worth holding?"""
from lab import *
m0 = int(np.flatnonzero(yr[tt] >= 2014)[0]) - 1; pr("SPY", SPY, m0); pr("IWM", IWM, m0); out = {}
bands = dict(micro=(5e7, 3e8), small=(3e8, 2e9), mid=(2e9, 1e10), large=(1e10, 1e15), b2=(2e9, 1e15), all=(3e8, 1e15)); mc = d["mc"]
for bn, (lo, hi) in bands.items():
    s = (mc >= lo) & (mc < hi); U = band(lo, hi); Ew = np.where(U, 0., np.nan); R, TO, _ = msim(Ew, U, 4000, 3); pr(f"{bn} EW", R, m0, TO)
    for fs in ("all", "acct"):
        for H in (3, 12):
            cc = cols(d["names"], fs); y = d[f"y{H}"]; t = np.full(len(mi), np.nan, "f4"); t[s] = target(y[s], mi[s], "ret"); XX = X[:, cc]; p = np.full(len(mi), np.nan, "f4"); p[s] = walk(XX[s], t[s], mi[s], None, H, ridge(XX[s], t[s])); P = dense(p); out[f"{bn}_{fs}_{H}"] = p
            for n in (20, 60): R, TO, _ = msim(P, U, n, 3, 2.); pr(f"{bn} {fs} H{H} top{n}", R, m0, TO)
np.savez(D / "b1_pred.npz", **out)
