"""Reverse splits seen in the prices themselves: the printed price leaps by 1.9 or more while the return does not. (stock, session of the first new price)"""
from lib22 import *
def splits():
    f_ = W / "rsplits.npz"
    if not f_.exists():
        jj, kk = [], []
        for j in range(N):
            p = np.array(P[:, j], "f8"); i = np.flatnonzero(np.isfinite(p))
            if len(i) < 60: continue
            r = np.array(CS[:, j], "f8"); f = np.log(p[i][1:] / p[i][:-1]) - (r[i[1:] + 1] - r[i[:-1] + 1]); w = np.flatnonzero(f > np.log(1.9)); jj += [j] * len(w); kk += (i[1:][w]).tolist()
        np.savez(f_, j=np.array(jj), k=np.array(kk))
    z = np.load(f_); return z["j"], z["k"]
