import sys; sys.path.insert(0, "../hourly_miner"); sys.dont_write_bytecode = True
from acct import Chunk as LC, target as LT, LIB, ptr
import numpy as np, pandas as pd, ctypes
import my_run as A; from replay import labsum, SIX
c = LC(2022, dec=True); W = LT(c, SIX, .2, 0); h = np.asarray((c.idx - pd.Timestamp("2020-01-01")) // pd.Timedelta("1h")); cc = np.array([{s: i for i, s in enumerate(A.syms)}[s] for s in c.cols]); A.account(W[:1].repeat(A.G, 0)[:, :1].repeat(A.N, 1) * 0, .1, 0, h0=A.T - 24); O = A._mm["O"]; R = A._mm["R"]
near = pd.DataFrame(c.u.T).rolling(12, min_periods=1).max().to_numpy().T > 0; bad = near & np.isnan(O[cc][:, h]); n = bad.sum(1)
for i in np.argsort(-n)[:12]:
    if n[i]: t = np.nonzero(bad[i])[0]; r = R[cc[i]][h[t[0]] - 1:h[t[-1]] + 1]; print(c.cols[i], n[i], str(c.idx[t[0]]), "to", str(c.idx[t[-1]]), "return across the gap", round(float((1 + r).prod() - 1), 3), "weight before", round(float(W[t[0] - 1, i]), 3))
tg = np.zeros((A.G, A.N), np.float32); q = np.nonzero(h % 4 == 3)[0]; q = q[(h[q] + 1) // 4 < A.G]; tg[np.ix_((h[q] + 1) // 4, cc)] = W[q]
_, _, _, pc = A.account(tg, .015, 0, h0=int(h[c.w0]), pnl=True); mine = pc[731:1096].sum(0)[cc]
# the lab's rule, coin by coin
p = np.zeros(c.N); L = np.zeros(c.N); day = {}
for t in range(c.w0, c.T):
    w = W[t - 1]; d = w - p; e = np.abs(d); go = (e >= 1e-9) & ((np.abs(w) <= 1e-7) | (e > .015)); d = np.where(go, d, 0); p = p + d; x = p * c.net[:, t] - np.abs(d) * c.side; L += x; p = p * (1 + c.ret[:, t]) / (1 + x.sum())
k = np.argsort(-np.abs(mine - L))[:8]; print("sum mine", mine.sum().round(3), "lab", L.sum().round(3)); print([(c.cols[i], round(float(mine[i]) * 100, 2), round(float(L[i]) * 100, 2)) for i in k])
