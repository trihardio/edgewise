"""Routes 1, 1h, 3, 5 as trades and as a daily marked-to-market book."""
import numpy as np
import pandas as pd

from spread import *


def trades(P, va, vb, N, hi, lo, gate=None, nx=3, maxd=60, min_qv=2e6, k=1.0, lag=0, skip=(), cn=None):
    """hi, lo in bps a day; hi = ("pay", D) means the trailing spread pays the round trip back within D days. gate: the dear-funding leg must trade at least `gate` bps above the other. lag: days the signal is late (stress)."""
    s, gap = signal(P, N, min_qv)
    sx = (P["fund_a"] - P["fund_b"]).rolling(nx, min_periods=nx).mean().shift(1)
    s, gap, sx = s.shift(lag), gap, sx.shift(lag)
    if cn is not None:                                                               # trailing spread at least cn daily wobbles of the gap
        s = s.where(s.abs() > cn * gap.diff().rolling(30, min_periods=14).std())
    S, G, X, oa, ob, fa, fb = (q.to_numpy(float) for q in (s * 1e4, gap * 1e4, sx * 1e4, P["o_a"], P["o_b"], P["fund_a"], P["fund_b"]))
    ha, hb = P["h_a"].to_numpy(float), P["h_b"].to_numpy(float)
    c1 = side_cost(P["o_a"].columns, va, vb) * k
    idx, out = P["o_a"].index, []
    for j, coin in enumerate(P["o_a"].columns):
        if coin in skip:
            continue
        both = np.isfinite(oa[:, j]) & np.isfinite(ob[:, j])
        h = 2e4 * side_cost([coin], va, vb)[coin] / hi[1] if isinstance(hi, tuple) else hi
        cand = np.flatnonzero((np.abs(S[:, j]) > h) & both & (np.abs(G[:, j]) < 500))    # 5% apart is a halt or another coin, not a price
        t = 0
        while True:
            z = cand[np.searchsorted(cand, t):]
            if gate is not None:
                z = z[np.sign(S[z, j]) * G[z, j] > gate]
            if not len(z) or z[0] >= len(idx) - 1:
                break
            e = z[0]
            sg, u = np.sign(S[e, j]), e + 1
            if not both[u]:
                t = e + 1
                continue
            while u < len(idx) - 1 and u - e < maxd and both[u + 1] and not sg * X[u, j] < lo:
                u += 1
            i = np.arange(e, u)
            pa, pb = oa[e:u + 1, j] / oa[e, j], ob[e:u + 1, j] / ob[e, j]
            base, reset = np.ones(u - e), np.zeros(u - e)                            # both legs go back to the first size when the coin has moved 1.5x or 0.6x
            for m in range(1, u - e):
                r = pa[m] / base[m - 1]
                base[m] = pa[m] if r > 1.5 or r < .6 else base[m - 1]
                reset[m] = abs(r - 1) * c1[coin] if base[m] == pa[m] else 0
            fd = sg * (np.nan_to_num(fa[i, j]) * pa[:-1] - np.nan_to_num(fb[i, j]) * pb[:-1]) / base
            d = sg * (np.diff(pb) - np.diff(pa)) / base + fd
            f = fd.sum()
            g = d.sum() - f
            d -= reset
            d[0] -= c1[coin]
            d[-1] -= c1[coin]
            up = np.nanmax((ha if sg > 0 else hb)[e:u, j] / (oa if sg > 0 else ob)[e:u, j]) - 1
            out.append((idx[e], idx[u], coin, sg, abs(S[e, j]), sg * G[e, j], f, g, 2 * c1[coin] + reset.sum(), d.sum(), u - e, up, d, pa[:-1] / base))
            t = u + 1
    return pd.DataFrame(out, columns="t out coin side s gap0 fund gap cost net days up path size".split())


def book(tr, a, b, slots=10, lev=1.0):
    """Daily profit in % of full capital: each trade uses lev / slots of capital as notional a leg. Dearest spread first."""
    idx = pd.date_range(a, b, freq="D", inclusive="left")
    p, n = np.zeros(len(idx)), np.zeros(len(idx), int)
    x = tr[(tr.t >= a) & (tr.t < b)].sort_values(["t", "s"], ascending=[True, False])
    took = []
    for q in x.itertuples():
        i = (q.t - idx[0]).days
        if n[i] >= slots:
            continue
        m = min(len(q.path), len(idx) - i)
        p[i:i + m] += q.path[:m] * lev / slots
        n[i:i + m] += 1
        took.append(q.Index)
    return pd.Series(p * 100, idx), pd.Series(n, idx), x.loc[took]


def stats(tr, a, b, slots=10, lev=1.0):
    p, n, x = book(tr, a, b, slots, lev)
    if len(x) < 10:
        return dict(n=len(x))
    on, yrs = p[n > 0], (b - a).days / 365.25
    eq = p.cumsum()
    wk = p.resample("W").sum()[n.resample("W").max() > 0]
    w = x.net > 0
    aw, al = x.net[w].mean(), -x.net[~w].mean() if (~w).any() else 0
    o = p.index.quarter % 2 == 1
    return dict(n=len(x), n_yr=len(x) / yrs, green=(on > 0).mean() * 100, weeks=(wk > 0).mean() * 100, worst_d=p.min(), win=w.mean() * 100, need=100 * al / (aw + al) if al else 0,
                net=x.net.mean() * 100, fund=x.fund.mean() * 100, gap=x.gap.mean() * 100, days=x.days.mean(), yr=p.sum() / yrs, odd=p[o].sum() / o.sum() * 365.25, even=p[~o].sum() / (~o).sum() * 365.25,
                dd=(eq.cummax() - eq).max(), busy=(n > 0).mean() * 100, used=n.mean() / slots * 100, sharpe=p.mean() / p.std() * 365 ** .5, by_year=" ".join(f"{v:.1f}" for v in p.groupby(p.index.year).sum()))


def stress(tr, P, a, b, slots, lev):
    """Worst same-day margin draw a venue, in % of that venue's half of the capital, if both sides are topped up to equal at every 00:00
    and every short prints its day high, every long its day low, at the same moment."""
    _, _, x = book(tr, a, b, slots, lev)
    i0 = P["o_a"].index
    n = {k: np.zeros(len(i0)) for k in "ab"}
    for q in x.itertuples():
        e = i0.get_loc(q.t)
        r = np.arange(e, e + len(q.path))
        for k in "ab":
            o, h, l = (P[f"{z}_{k}"][q.coin].to_numpy(float)[r] for z in "ohl")
            short = (q.side > 0) == (k == "a")
            w = lev / slots * q.size
            n[k][r] += np.nan_to_num(w * ((h / o - 1) if short else (1 - l / o)))
    return {k: (round(n[k].max() / .5 * 100), str(i0[n[k].argmax()])[:10]) for k in "ab"}
