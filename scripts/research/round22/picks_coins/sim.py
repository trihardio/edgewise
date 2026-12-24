"""A book of picks as it is really held: every day a new slice of 1/h of the account buys the best n coins (and shorts the worst n), keeps the units
for h days and closes. No free resizing. Costs on the net units traded of each coin, funding by the hour it is paid."""
from lib import *

_f = np.load(H / "data/hourly.npy", mmap_mode="r")
_p = H / "data/p04.npz"
if not _p.exists():
    P, FU = np.full((len(days) + 1, len(coins)), np.nan, "float32"), np.zeros((len(days) + 1, len(coins)), "float32")
    T0 = int(days[0].timestamp())
    for i, r in enumerate(coins.itertuples()):
        x = np.asarray(_f[r.a:r.b])
        s = (T0 - r.t0) // 3600 + np.arange(len(days) + 1) * 24 + 4
        ok = (s >= 0) & (s < len(x))
        P[ok, i] = x[s[ok], 0]
        c = np.r_[0, np.cumsum(x[:, 5], dtype="float64")]
        FU[:, i] = c[np.clip(s + 24, 0, len(x))] - c[np.clip(s, 0, len(x))]
        k = np.flatnonzero(ok)
        if len(k) and k[-1] + 1 <= len(days):
            P[k[-1] + 1, i] = x[-1, 3]  # the last traded price: a dead coin leaves here
    np.savez(_p, P=P, F=FU)
_z = np.load(_p)
P4, F4 = _z["P"].astype("float64"), np.nan_to_num(_z["F"]).astype("float64")   # P4[k] = price at 04:00 UTC of day k; F4[k] = funding from there to the next 04:00
P4F = pd.DataFrame(P4).ffill().to_numpy()


def book(W, h, cost=1., start="2021-08-01", end="2026-12-20", mark=False):
    """W[d] = weights decided at the close of day d (sum of absolutes = 1 for a full slice). Returns the daily net return, dated by the day whose 04:00 starts it."""
    a, b = days.get_loc(pd.Timestamp(start)), days.get_loc(pd.Timestamp(end))
    E, out = 1., np.zeros(len(days))
    U = np.zeros(W.shape[1])
    q = []
    for k in range(a + 1, b + 1):
        px = P4F[k]
        w = np.nan_to_num(W[k - 1]) * np.isfinite(P4[k])
        new = U.copy()
        if len(q) == h:
            new = new - q.pop(0)
        u = np.where(w != 0, w * E / h / np.where(px > 0, px, 1), 0)
        q.append(u)
        new = new + u
        new[np.abs(new) * np.nan_to_num(px) < 1e-12] = 0
        c = np.nansum(np.abs(new - U) * px * SIDE) * cost
        nx = np.where(np.isfinite(P4F[k + 1]), P4F[k + 1], px)
        g = np.nansum(new * (nx - px)) - np.nansum(new * px * F4[k])
        out[k] = (g - c) / E
        E += g - c
        if E <= 0:
            out[k:] = -1
            break
        U = new
    return pd.Series(out, days).iloc[a + 1:b + 1]


def picks(sc, n, side="both", ban=None, equal=True):
    """The best n long and the worst n short, half the account a side."""
    up = pd.DataFrame(np.where(ban, np.nan, sc) if ban is not None else sc).rank(axis=1, ascending=False, method="first").to_numpy()
    dn = pd.DataFrame(sc).rank(axis=1, ascending=True, method="first").to_numpy()
    m = np.isfinite(sc).sum(1, keepdims=True) >= 30
    L, S = (up <= n) & m, (dn <= n) & m
    L, S = L / np.maximum(L.sum(1, keepdims=True), 1), S / np.maximum(S.sum(1, keepdims=True), 1)
    return {"both": (L - S) / 2, "long": L * 1., "short": -S * 1.}[side]
