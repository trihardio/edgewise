"""Factor-neutral weights: signal over own risk, with the market and the main shared moves projected out."""
from ml import *


def neutral(P, S, K=1, win=90, pen=np.inf, wmax=.06, mkt=True):
    """S: centred score by day x coin (NaN outside the universe). Row d uses closes up to d. Gross 1, each name at most wmax.
    K principal moves of the last `win` days plus the equal-weight market are removed (pen=inf: exactly)."""
    r = P.c.pct_change(fill_method=None).clip(-.5, .5).to_numpy()
    s, out = S.to_numpy(), np.zeros(S.shape)
    vol = P.vol.clip(lower=.01).to_numpy()
    for t in range(win, len(s)):
        ix = np.where(~np.isnan(s[t]) & ~np.isnan(vol[t]))[0]
        if len(ix) < 15:
            continue
        R = np.nan_to_num(r[t - win + 1:t + 1, ix]) / vol[t, ix]          # in units of each coin's own risk
        cols = [np.ones(len(ix))] if mkt else []                          # equal risk market
        cols.append(1 / vol[t, ix] * vol[t, ix].mean())                   # zero net dollars
        if K:
            _, _, V = np.linalg.svd(R - R.mean(0), full_matrices=False)
            cols += list(V[:K])
        F = np.linalg.qr(np.array(cols).T)[0]
        a = s[t, ix] - s[t, ix].mean()
        z = a - F @ (F.T @ a)                                             # risk units
        w = z / vol[t, ix]
        w /= np.abs(w).sum()
        w = np.clip(w, -wmax, wmax)
        out[t, ix] = w / np.abs(w).sum()
    return pd.DataFrame(out, S.index, S.columns)


def ema(T, n):
    return T.ewm(span=n, adjust=False).mean()
