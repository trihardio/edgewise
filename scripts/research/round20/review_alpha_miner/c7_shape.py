"""Leak test: the five open-interest and long/short facts become random numbers, but stay missing exactly where the files are missing.
Any gain over the 'drop' run can only come from knowing which coins have a file. Also: that knowledge alone as a simple book."""
import numpy as np, pandas as pd
A = "../alpha_miner/data/crypto/"; X = np.array(np.load(A + "X.npy", mmap_mode="r")); nm = pd.read_csv(A + "names.csv").iloc[:, 0].tolist(); g = np.random.default_rng(20)
rk, net, u = np.load(A + "rank.npy"), np.load(A + "net.npy"), np.load(A + "uni.npy").astype(bool); idx = pd.DatetimeIndex(np.load(A + "idx.npy")); has = np.isfinite(X[nm.index("ls")])
for n in ("doi", "oiq", "ls", "tta", "ttp"):
    i, ok = nm.index(n), np.isfinite(X[nm.index(n)]); e = g.standard_normal(ok.shape).astype("f4")
    if n != "doi":
        for t in range(1, e.shape[1]): e[:, t] = .95 * e[:, t - 1] + .312 * e[:, t]
    X[i] = np.where(ok, e, np.nan)
np.save("lab_shape/data/crypto/X.npy", X)
vol = np.clip(np.nan_to_num(X[nm.index("vo")], nan=.1), .01, None); m = u & (rk > 100) & (rk <= 150); r = np.zeros(net.shape[1])
for t in range(net.shape[1] - 1):
    a, b = m[:, t] & has[:, t], m[:, t] & ~has[:, t]
    if a.sum() > 4 and b.sum() > 4: wa, wb = 1 / vol[a, t], 1 / vol[b, t]; r[t + 1] = .5 * (wa @ net[a, t + 1]) / wa.sum() - .5 * (wb @ net[b, t + 1]) / wb.sum()
x = pd.Series(r, idx)["2022":"2026-11-30"]; print("long 'has a file', short 'has none', rank 101-150, before costs: sharpe", round(x.mean() / x.std() * 365 ** .5, 2), "a year", round(100 * ((1 + x).prod() ** (365 / len(x)) - 1), 1), {int(y): round(100 * float((1 + v).prod() - 1)) for y, v in x.groupby(x.index.year)})
