"""Why my account and the lab's differ in 2022-25: the lab's own code (read only) step by step against mine."""
import sys; sys.path.insert(0, "../hourly_miner"); sys.dont_write_bytecode = True
from acct import Chunk as LC, target as LT, sim as LS
import numpy as np, pandas as pd
sys.path.insert(0, "."); import attack as A
lab = pd.read_csv("../hourly_miner/returns_six.csv", index_col=0, parse_dates=True).ret
raw = A.labsum(A.SIX, 0)[0]; z = A.norm(raw)
for y in (2022, 2024):
    c = LC(y, dec=True); W = LT(c, A.SIX, .2, 0); x, tu = LS(c, W, .015, 0, 1, end=c.T); print(y, "lab code again vs file", round(np.abs(x - lab[str(y)].reindex(x.index)).max(), 7), "turnover", round(tu, 3))
    h = (c.idx - pd.Timestamp("2020-01-01")) // pd.Timedelta("1h"); h = np.asarray(h); cc = np.array([A.pos[s] for s in c.cols]); yr = np.nonzero((h % 4 == 0) & (c.idx.year == y))[0]
    a = W[yr - 1]; b = z[h[yr] // 4][:, cc]; dd = np.abs(a - b).sum(1); print("  target gap by day (sum of |difference|): first", dd[:6].round(3), "day 10", dd[60].round(4), "day 40", dd[240].round(4), "mean after day 40", dd[240:].mean().round(5), "gross lab", np.abs(a).sum(1).mean().round(3), "mine", np.abs(b).sum(1).mean().round(3))
    fh = np.nonzero(c.idx.year == y)[0]; print("  hours between bars where the lab target moves:", (np.abs(np.diff(W[fh], axis=0)).sum(1) > 1e-4).reshape(-1)[:24].astype(int))
    if not A._mm: A.account(z, .015, 0, h0=A.T - 24)
    R = A._mm["R"][cc][:, h[fh]]; e = np.abs(R - c.ret[:, fh]); u = c.u[:, fh]; print("  hourly return gap among members: max", e[u].max(), "hours over 1bp", int((e[u] > 1e-4).sum())); pay = c.ret[:, fh] - c.net[:, fh]; f = A._mm["F"][cc][:, h[fh] + 1 if h[fh][-1] + 1 < A.T else np.minimum(h[fh] + 1, A.T - 1)]; print("  funding gap", np.abs(pay - f)[u].max(), int((np.abs(pay - f)[u] > 1e-6).sum()))
    # my account arrays, but only one ingredient swapped at a time for the lab's
    for nm in ("mine", "lab targets hourly"):
        pass
    g = A.account(z, .015, 0, h0=int(h[fh][0]))[str(y)]; g.index = g.index.tz_localize(None); print("  mine", round(((1 + g).prod() - 1) * 100, 1), "lab", round(((1 + x[str(y)]).prod() - 1) * 100, 1))
    W2 = np.zeros_like(W); W2[yr - 1] = b; 
    for k in range(3): W2[yr[yr + k < c.T] + k] = b[yr + k < c.T]
    q = LS(c, W2, .015, 0, 1, end=c.T)[0]; print("  lab sim on my targets", round(((1 + q).prod() - 1) * 100, 1))
    for s_ in range(4): n = LS(c, W * (1 + .001 * (s_ - 1.5)), .015, 0, 1, end=c.T)[0]; print("  lab sim, targets x", 1 + .001 * (s_ - 1.5), round(((1 + n).prod() - 1) * 100, 1))
