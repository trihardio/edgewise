"""Where a book's money comes from: rank bucket x 'has a long/short file'. c5_where.py folder kind (plain 5-day smoothing, before costs)"""
import sys; from c4_account import *
rk = np.load(A + "rank.npy").T; nm = pd.read_csv(A + "names.csv").iloc[:, 0].tolist(); X = np.load(A + "X.npy", mmap_mode="r"); has = np.isfinite(np.array(X[nm.index("ls")])).T; u = np.load(A + "uni.npy").astype(bool).T
W = slow(M / full, 5)[:-1]; E1 = W * (R0[1:] - fpay[1:]); s = slice(a0, f0 - 1); pool = np.array([R0[t + 1][u[t]].mean() if u[t].any() else 0 for t in range(T - 1)]); yr = (f0 - 1 - a0) / 365
print(fold, kind, "| % a year before costs, share of gross, average net position, net position's gain over the pool")
for n, m in (("rank 1-100, file", (rk <= 100) & has), ("rank 1-100, none", (rk <= 100) & ~has), ("rank 101-150, file", (rk > 100) & (rk <= 150) & has), ("rank 101-150, none", (rk > 100) & (rk <= 150) & ~has), ("past rank 150", ~(rk <= 150))):
    m = m[:-1]; w = np.where(m, W, 0)[s]; e = np.where(m, E1, 0)[s]; print(f"{n:20} {100 * e.sum() / yr:6.1f}  {np.abs(w).sum() / np.abs(W[s]).sum():5.2f}  {w.sum(1).mean():+.3f}  {100 * (e.sum(1) - w.sum(1) * pool[s]).sum() / yr:6.1f}", {int(y): round(100 * float(e[idx[s.start:s.stop].year == y].sum()), 1) for y in range(2022, 2027)})
