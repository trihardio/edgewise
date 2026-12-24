"""Small banks nobody follows: every month a twelfth of the money buys all banks of a cap band at the close after month-end, holds 252 sessions untouched (no daily rebalancing, so no bid-ask bounce in the return), real spreads"""
from book22 import *
c = duckdb.connect(); b = c.execute(f"select distinct cik, any_value(sic) sic from '{F19}/idx.parquet' where sic in ('6035','6036','6022','6021','6712') group by 1").df(); b["j"] = b.cik.map(JX); J = b.dropna().j.astype(int).values; a6 = int(np.searchsorted(yr, 2016)); RR = np.stack([rcol(j) for j in J], 1); ME_ = np.flatnonzero(ym[1:] != ym[:-1])
def cohort(lo, hi, J_=J, RR_=RR, H=252, pick=None, cost=1., own=None):
    val = np.zeros((T, 0)); V = []
    for m in ME_[ME_ > 500]:
        if m + 2 >= T: continue
        mc = np.array([MC[m, j] for j in J_]); p = np.array([P[m, j] for j in J_]); hs = spread(J_, np.full(len(J_), m + 1), np.where(np.isfinite(mc), mc, 1e8)); u = (mc >= lo) & (mc < hi) & (p >= 2) & (hs < .02) & (LAST[J_] > m + 1)
        if pick is not None: u &= pick(m, J_)
        ix = np.flatnonzero(u)
        if len(ix) < 5: continue
        e = min(m + 2 + H, T); g = np.cumprod(1 + RR_[m + 2:e][:, ix], 0); g[-1] -= g[-1] * (hs[ix] + .0005) * cost; g = g * (1 - (hs[ix] + .0005) * cost); w = g.mean(1); r = np.full(T, np.nan); r[m + 2:e] = np.r_[w[0], w[1:] / w[:-1]] - 1; V.append(r); n_.append(len(ix))
    return np.nan_to_num(np.nanmean(np.array(V), 0))
import warnings; warnings.simplefilter("ignore")
for lo, hi in ((3e7, 1e8), (5e7, 3e8), (1e8, 5e8), (3e8, 1e9), (1e9, 5e9)): n_ = []; r = cohort(lo, hi); line(f"banks ${lo/1e6:.0f}-{hi/1e6:.0f}m", r); print("    names %.0f corr IWM %.2f SPY %.2f; hedged .5 IWM:" % (np.mean(n_), np.corrcoef(r[a6:], IWM[a6:])[0, 1], np.corrcoef(r[a6:], SPY[a6:])[0, 1])); line("", r - .5 * IWM)
n_ = []; line("banks $50-300m at 2x costs", cohort(5e7, 3e8, cost=2)); line("IWM", IWM); line("SPY", SPY)
A = np.c_[np.ones(T - a6), IWM[a6:], SPY[a6:]]; r = cohort(5e7, 3e8); bb, *_ = np.linalg.lstsq(A, r[a6:], rcond=None); u = r[a6:] - A @ bb; print("extra over IWM and SPY %.1f%% t %.1f betas %s" % (25200 * bb[0], bb[0] / np.sqrt(np.linalg.inv(A.T @ A)[0, 0] * u.var()), bb[1:].round(2)))
