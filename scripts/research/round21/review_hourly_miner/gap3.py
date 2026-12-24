import sys; sys.path.insert(0, "../hourly_miner"); sys.dont_write_bytecode = True
from acct import Chunk as LC
import numpy as np, pandas as pd
import my_run as A
A.account(np.zeros((A.G, A.N), np.float32), .1, 0, h0=A.T - 24); mm = A._mm; tot = {}
for y in range(2021, 2027):
    c = LC(y); h = np.asarray((c.idx - pd.Timestamp("2020-01-01")) // pd.Timedelta("1h")); k = np.nonzero((c.idx.year == y) & (h < A.T - 1))[0]; cc = np.array([{s: i for i, s in enumerate(A.syms)}[s] for s in c.cols])
    r = mm["R"][cc][:, h[k]]; fu = mm["F"][cc][:, h[k] + 1]; near = pd.DataFrame(c.u[:, k].T).rolling(12, min_periods=1).max().to_numpy().T > 0; d = np.where(near, r - c.ret[:, k], 0); i, t = np.nonzero(np.abs(d) > .002); print(y, "return gaps over 0.2% while a member or just after:", len(i), [(c.cols[a], str(c.idx[k[b]])[:13], round(float(r[a, b]), 3), round(float(c.ret[a, k[b]]), 3)) for a, b in list(zip(i, t))[:14]])
    e = np.where(near, (c.ret - c.net)[:, k] - fu, 0); print("   funding gaps", int((np.abs(e) > 1e-5).sum()), "member hours without a bar", int((near & np.isnan(mm["O"][cc][:, h[k]])).sum()))
