"""Held parts as a matrix of daily positions, and the account that follows any such matrix (round 19's own pnl and band, with this round's costs)."""
from sim import *


def held(sleeves, ret, net, alive, g=None):
    """sleeves = [(raw targets, K, weight)]: every day 1/K of a sleeve is bought anew at that day's raw targets and then left alone for K days. Row t is held from t's fill.
    g = growth of each coin used for the drift (default: its own; the luck check hands in another coin's)."""
    T, N = ret.shape; g = ret if g is None else g; out = np.zeros((T, N))
    ks = [k for _, k, _ in sleeves]; st0 = np.cumsum([0] + ks[:-1]); H = np.zeros((sum(ks), N))
    for t in range(T):
        for (W, K, w), s in zip(sleeves, st0): H[s + t % K] = W[t] * w / K
        if not alive[t].all(): H[:, ~alive[t]] = 0
        n = H.sum(0); out[t] = n; H = H * (1 + g[t]) / (1 + (n * net[t]).sum())
    return out


def resized(sleeves):
    return sum(w * pd.DataFrame(W).rolling(K, min_periods=1).mean().to_numpy() for W, K, w in sleeves)


def acct(W, ret, net, alive, side, band=0., k=1.):
    """Account that goes to row t of W at t's fill, coin by coin only when it is more than `band` away. Returns daily return and turnover."""
    T, N = W.shape; h = np.zeros(N); out = np.zeros(T); tn = np.zeros(T)
    for t in range(T):
        w = np.where(alive[t], W[t], 0); go = (np.abs(w - h) > band) | ((np.abs(w) < 1e-9) & (h != 0)); n = np.where(go, w, h) if band else w
        d = np.abs(n - h); c = k * (d * side).sum(); p = (n * net[t]).sum(); out[t] = p - c; tn[t] = d.sum(); h = n * (1 + ret[t]) / (1 + p - c)
    return out, tn


def vt(W, cret, tv=.15, cap=3., win=60):
    """Round 19's volatility target: today's weights over the last `win` closed days, smoothed 5 days. W and cret on the same rows (row t of cret = the last CLOSED day before fill t)."""
    v = np.zeros(len(W))
    for t in range(win, len(W)):
        ix = np.nonzero(W[t])[0]
        if len(ix): v[t] = (cret[t - win + 1:t + 1][:, ix] @ W[t, ix]).std() * 365 ** .5
    return W * pd.Series(np.minimum(tv / np.maximum(v, .05), cap)).ewm(span=5).mean().to_numpy()[:, None]


def panel():
    Z = np.load(ME / "data/panel.npz", allow_pickle=True); f = lambda k: Z[k].astype(float)
    sh = lambda W: np.vstack([np.zeros(W.shape[1]), W[:-1]]).astype(float)
    return dict(d=pd.DatetimeIndex(Z["days"]), cols=[str(c) for c in Z["cols"]], ret=f("ret"), net=f("net"), al=Z["alive"], cl=sh(Z["cret"]), side=Z["side"], side0=Z["side0"], sh=sh, Z=Z)
