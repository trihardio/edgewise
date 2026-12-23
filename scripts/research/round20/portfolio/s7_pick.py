"""Books picked each January from earlier years only (used by s7 and s9)."""
from mix import *
def pick(R, y, k, pool, by="sharpe"):
    """Books for year y from the years before it: best past return over cash per unit of risk, shrunk by T/(T+2), no twin of one already in, k a place."""
    h = R.loc[:f"{y-1}-12-31", pool]; n = h.notna().sum(); h = h.loc[:, n >= 364]; Y = h.rolling(5).sum(); v = np.maximum(Y.std() * 73 ** .5, FLOOR); yrs = h.notna().sum() / 365; e = (h.mean() * 365 - CASH) * yrs / (yrs + 2); q = (e / v if by == "sharpe" else e).sort_values(ascending=False); C = Y.corr(min_periods=200); out = []
    for b in q.index[q > 0]:
        if sum(PL[b] == PL[o] for o in out) < k and all(not C.loc[b, o] >= .7 for o in out): out.append(b)
    return out
no = {"flow1", "listing1", "kick", "prize", "etf", "drain", "paper", "phys", "macro", "tcarry", "volopt"}                    # not holdable at this size, not checkable, or the review says no
pool = [n for n in N if n not in no]
