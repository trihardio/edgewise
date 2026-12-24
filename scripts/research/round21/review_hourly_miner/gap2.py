import sys; sys.path.insert(0, "../hourly_miner"); sys.dont_write_bytecode = True
from acct import Chunk as LC, target as LT, sim as LS, LIB, ptr
import numpy as np, pandas as pd, ctypes
import my_run as A; from replay import labsum, SIX
z = A.norm(labsum(SIX, 0)[0]); g = np.random.default_rng(1); f = lambda d: ((1 + d).prod() - 1) * 100
for y in (2022, 2024):
    c = LC(y, dec=True); W = LT(c, SIX, .2, 0); h = np.asarray((c.idx - pd.Timestamp("2020-01-01")) // pd.Timedelta("1h")); cc = np.array([{s: i for i, s in enumerate(A.syms)}[s] for s in c.cols]); a = []; b = []; e = []
    Z = np.zeros((A.G, A.N), np.float32); q = np.nonzero((h % 4 == 3) & (h >= 0))[0]; q = q[(h[q] + 1) // 4 < A.G]; Z[np.ix_((h[q] + 1) // 4, cc)] = W[q]; h0 = int(h[c.w0])
    for k in range(12):
        j = (1 + g.uniform(-.01, .01, (A.G, A.N))).astype(np.float32); Zj = Z * j; Wj = np.zeros_like(W); ok = (h + 1) // 4 < A.G; Wj[ok] = Zj[(h[ok] + 1) // 4][:, cc]
        a.append(f(LS(c, Wj, .015, 0, 1, end=c.T)[0])); b.append(f(A.account(Zj, .015, 0, h0=h0)[str(y)]))
    print(y, "same jittered targets: lab account", np.round(a, 1), "mean", np.mean(a).round(1), "| mine", np.round(b, 1), "mean", np.mean(b).round(1))
