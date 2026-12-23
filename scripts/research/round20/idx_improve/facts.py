"""Extra facts for sizing, exits and exposure, all known at the close of t."""
from lib import *
def roll(x, n, f="mean", mp=None): return getattr(pd.DataFrame(np.asarray(x)).rolling(n, min_periods=mp or int(.75 * n)), f)().to_numpy("float32")
_f = {}
def fact(n):
    if n in _f: return _f[n]
    p = D / f"x_{n}.npy"
    if not p.exists():
        r, C, U = m("r"), m("C"), m("U"); X = pd.Series(m("X"))
        if n == "atrp": v = m("a14") / C
        elif n == "es": s = np.sort(np.lib.stride_tricks.sliding_window_view(np.asarray(r), 120, axis=0), axis=2)[:, :, :6].mean(2) if False else None; v = roll(np.minimum(r, 0) ** 2, 120) ** .5          # downside size of a day, 120 sessions
        elif n == "dn": v = roll((r <= -.065).astype("float32"), 120, "sum")                                          # limit-like falls in 120 sessions
        elif n == "lock": v = roll(np.asarray(m("nosell")).astype("float32"), 250, "sum")                              # sessions locked at the lower limit in a year
        elif n == "ext": v = C / m("ma50") - 1
        elif n == "secr": v = secmean(r)
        elif n == "ewr": u = np.vstack([np.zeros((1, N), bool), U[:-1]]); v = np.nanmean(np.where(u, np.clip(r, -.35, .35), np.nan), 1)
        elif n == "gap": v = roll(np.minimum(m("O") / np.vstack([C[:1], C[:-1]]) - 1, 0), 120, "min")                 # worst opening gap in 120 sessions
        np.save(p, np.ascontiguousarray(v, "float32"))
    _f[n] = np.load(p, mmap_mode="r"); return _f[n]
def secmean(x):
    """Mean of a fact over yesterday's liquid members of each stock's sector (today's labels), as a session x stock matrix."""
    s, u = m("sec"), np.vstack([np.zeros((1, N), bool), m("U")[:-1]]); out = np.zeros((T, N), "float32"); y = np.where(u, np.clip(x, -.35, .35), 0)
    for g in np.unique(s): k = s == g; out[:, k] = (y[:, k].sum(1) / np.maximum(u[:, k].sum(1), 1))[:, None]
    return out
def norm(v, lo, hi):
    """A size multiplier around 1: v over its median among the day's tradable stocks, clipped."""
    med = np.nanmedian(np.where(m("U"), v, np.nan), 1); return np.nan_to_num(np.clip(v / med[:, None], lo, hi), nan=lo).astype("float32")
def level(r): return np.cumprod(1 + np.nan_to_num(r), 0)
SEC = np.unique(m("sec"), return_inverse=True)[1].astype("int16"); SECG = np.broadcast_to(SEC, (T, N))
def secbreadth(minn=5):
    """Share of a stock's sector (liquid names, today's labels) that closed above its own 50-day average; NaN with fewer than minn names."""
    with np.errstate(invalid="ignore"): a = (m("C") > m("ma50")) & m("U")
    u = m("U") & np.isfinite(m("ma50")); s = m("sec"); out = np.full((T, N), np.nan, "float32")
    for g in np.unique(s):
        k = s == g; n = u[:, k].sum(1); out[:, k] = np.where(n >= minn, a[:, k].sum(1) / np.maximum(n, 1), np.nan)[:, None]
    return out
def ones(v): return np.broadcast_to(np.asarray(v, "float32"), (T, N))
