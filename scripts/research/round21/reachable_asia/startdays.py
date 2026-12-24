"""Each book's rule on every start day (HK) or every second one (SG, MY): worst, mean, best."""
import numpy as np, pandas as pd, warnings
from feat import *; from learn import scores, picks
from book import book, stats
warnings.filterwarnings("ignore")
for m, mn, px, kind, gate, step, jump, a0, Y0 in (("sg", 1e5, .05, "ret", 1, 40, 2, 2003, 2001), ("hk", 1e6, 0, "ret", 0, 20, 1, 2012, 2010), ("my", 3e5, .1, "rank", 0, 40, 2, 2007, 2005)):
    A = load(m); dt = pd.DatetimeIndex(A["dates"]); T = len(dt); dd, L = dead(A["c"]); C = ff(A["c"]); can = A["can"]; yr = np.asarray(dt.year); s0 = np.searchsorted(dt, pd.Timestamp(f"{Y0}-01-01")); o = []
    for off in range(0, step, jump):
        days = np.arange(260 + off, T - 2, step); F = facts(A, days, m); R = forward(A, days, dd, L); ok = (F["traded60"] > .85) & (F["value"] > mn) & can[days] & (A["raw"][days] >= px); ok &= A["known"][days] if "known" in A else True; g = None
        if gate:
            lr = np.zeros(T)
            for i in range(len(days)): w = ok[i]; a = days[i] + 1; b = days[i + 1] + 1 if i + 1 < len(days) else T - 1; p = C[a:b + 1, w] / C[a, w]; e = np.nanmean(p, 1); lr[a + 1:b + 1] = np.nan_to_num(e[1:] / e[:-1] - 1)
            ix = np.cumprod(1 + lr); g = ix > pd.Series(ix).rolling(200, 1).mean().to_numpy()
        S, _ = scores(F, np.where(ok, R, np.nan), ok & np.isfinite(R), yr[days], Y0, kind); o.append(book(C, can, A["buy"], A["sell"], picks(np.where(ok, S, np.nan), days, 20, 2.5, g), dd, L, s0)[0][yr >= a0])
    q = pd.DataFrame([stats(r) for r in o]); al = stats(np.mean(o, 0)); print(m, len(o), "start days: cagr worst/mean/best", q.cagr.min().round(1), q.cagr.mean().round(1), q.cagr.max().round(1), "sharpe", q.sharpe.min().round(2), q.sharpe.mean().round(2), q.sharpe.max().round(2), "fall", q.dd.min().round(0), q.dd.mean().round(0), q.dd.max().round(0), "| all together", {k: round(float(v), 2) for k, v in al.items()}, flush=True)
