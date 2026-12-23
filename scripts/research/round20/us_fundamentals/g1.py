"""Trees on all sizes together ($50m+), judged by the monthly book in each size band. g1.py <H>"""
from lab import *
H = int(sys.argv[1]); y = d[f"y{H}"]; t = target(y, mi, "ret"); m0 = int(np.flatnonzero(yr[tt] >= 2014)[0]) - 1; out = {}
for fs in ("all", "acct"):
    XX = X[:, cols(d["names"], fs)]; p = walk(XX, t, mi, None, H, tree(XX, t, seeds=2)); out[f"{fs}_{H}"] = p; P = dense(p); np.savez(D / f"g1_{H}.npz", **out)
    for bn, lo, hi in (("micro", 5e7, 3e8), ("small", 3e8, 2e9), ("mid", 2e9, 1e10), ("large", 1e10, 1e15), ("300m+", 3e8, 1e15)):
        for n in (20, 60): R, TO, _ = msim(P, band(lo, hi), n, 1 if H == 1 else 3, 2.); pr(f"gbm {bn} {fs} H{H} top{n}", R, m0, TO)
