"""Follow single trades hour by hour. Enter at the open of 04:00 UTC the day after the signal; stop first when one hour holds both the stop and the target;
an hour that opens past the stop fills at its open; time exit at the open H days later; a coin that dies leaves at its last price."""
from lib import *

_f = np.load(H / "data/hourly.npy", mmap_mode="r")
_T0 = int(days[0].timestamp())


def walk(d, i, side, stop, target, hold, cost=1.):
    """Arrays of equal length: day index, coin index, +1/-1, stop and target distance as shares of the entry (np.inf = none), days held at most.
    Returns DataFrame: net (share of the entry, after costs and funding), why (0 time, 1 stop, 2 target, 3 died), hours."""
    d, i, side = (np.asarray(x) for x in (d, i, side))
    stop, target, hold = (np.broadcast_to(np.asarray(x, float), d.shape) for x in (stop, target, hold))
    net, why, hrs = np.full(len(d), np.nan), np.full(len(d), -1, "int8"), np.zeros(len(d), "int32")
    M = int(hold.max()) * 24
    for c in np.unique(i):
        r = coins.iloc[c]
        x = np.asarray(_f[r.a:r.b])
        n = len(x)
        e = np.flatnonzero(i == c)
        s = (_T0 - r.t0) // 3600 + d[e] * 24 + FILL
        ok = (s >= 0) & (s < n)
        e, s = e[ok], s[ok]
        ok = x[s, 4] > 0
        e, s = e[ok], s[ok]
        if not len(e):
            continue
        ep, sg, T = x[s, 0].astype(float), side[e], (hold[e] * 24).astype(int)
        pad = np.full((M + 1, 4), np.nan, "float32")
        y = np.vstack([x[:, :4], pad])
        w = lambda k: np.lib.stride_tricks.sliding_window_view(y[:, k], M)[s]
        hi, lo, op = w(1), w(2), w(0)
        up = np.where(sg[:, None] > 0, hi, 2 * ep[:, None] - lo)  # mirror a short into a long around its entry
        dn = np.where(sg[:, None] > 0, lo, 2 * ep[:, None] - hi)
        on = np.where(sg[:, None] > 0, op, 2 * ep[:, None] - op)
        S, G = ep * (1 - stop[e]), ep * (1 + target[e])
        live = np.arange(M)[None, :] < T[:, None]
        with np.errstate(invalid="ignore"):
            hs, hg = (dn <= S[:, None]) & live, (up >= G[:, None]) & live
        fs, fg = np.where(hs.any(1), hs.argmax(1), M + 9), np.where(hg.any(1), hg.argmax(1), M + 9)
        end = np.minimum(T, n - s)  # hours until the time exit or the coin's last bar
        died = n - s < T
        unfinished = died & (r.t0 + 3600 * n > _T0 + 86400 * (len(days) - 25))
        px_end = np.where(died, x[n - 1, 3], y[np.minimum(s + T, n), 0])
        px_end = np.where(sg > 0, px_end, 2 * ep - px_end)
        k = np.arange(len(e))
        st_px = np.minimum(S, on[k, np.minimum(fs, M - 1)])
        gt_px = np.maximum(G, on[k, np.minimum(fg, M - 1)])
        a, b = fs <= fg, fg < fs
        a, b = a & (fs < M), b & (fg < M)
        out = np.where(a, st_px, np.where(b, gt_px, px_end))
        h = np.where(a, fs + 1, np.where(b, fg + 1, end)).astype(int)
        cf = np.r_[0, np.cumsum(x[:, 5], dtype="float64")]
        fund = cf[np.minimum(s + h, n)] - cf[s]
        v = out / ep - 1 - sg * fund - 2 * SIDE[c] * cost
        v[unfinished & ~a & ~b] = np.nan
        net[e], why[e], hrs[e] = v, np.where(a, 1, np.where(b, 2, np.where(died, 3, 0))), h
    return pd.DataFrame(dict(net=net, why=why, hours=hrs))


if __name__ == "__main__":  # self-check on one coin against the plain forward returns
    F = np.load(H / "data/fwd.npz")
    j = keys.index("binance:SOLUSDT")
    d = np.arange(1200, 1400)
    for g in (1, -1):
        v = walk(d, np.full(200, j), np.full(200, g), np.inf, np.inf, 7)
        t = g * (F["ret7"][d, j] - F["fund7"][d, j]) - 2 * SIDE[j]
        assert np.allclose(v.net, t, atol=2e-5), (np.abs(v.net - t).max())
    v = walk(d, np.full(200, j), np.full(200, 1), .05, .05, 7)
    assert ((v.why == 1) & (v.net > -.049)).sum() == 0 and ((v.why == 2) & (v.net < .045)).sum() == 0, v.describe()
    assert (((v.why == 1) == (F["mae7"][d, j] <= -.05)) | (v.why == 2)).all()
    print("walker agrees with the plain returns", v.why.value_counts().to_dict())
