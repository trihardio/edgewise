"""Equal-weight hold of a tier, rebalanced every 20 sessions, one session late, costs on turnover."""
from lib import *


def ew(m, P, U, S, E):
    r = m["ret"].fillna(0).to_numpy(float); u = U.to_numpy(); tk = np.nan_to_num(P["tick"], nan=.01); idx = P["idx"]
    a, b = idx.searchsorted(pd.Timestamp(S)), idx.searchsorted(pd.Timestamp(E)); w = np.zeros(u.shape[1]); q = 1.0; out = []; tgt = None
    for t in range(a, b):
        g = 1 + (w * r[t]).sum(); w = w * (1 + r[t]) / g; q *= g
        if tgt is not None:
            dw = tgt - w; q *= 1 - (np.where(dw > 0, dw * BUY_FEE, -dw * SELL_FEE) + abs(dw) * tk[t]).sum(); w = tgt; tgt = None
        out.append(q)
        if (t - a) % 20 == 0 and u[t].any(): tgt = u[t] / u[t].sum()
    return pd.Series(out, idx[a:b])
