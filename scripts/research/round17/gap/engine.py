"""One account of hedged pairs, marked every hour. Decision at the close of hour t, both legs traded at the open of hour t+1.
A pair = the same number of coins long on spot and short on the perp. P&L in fractions of the pair's spot cost. A stamp at hour u is
paid only to a pair that was open before u. When one leg has no trade the pair keeps its last mark and cannot be traded.
A pair is closed at the next open after the coin trades at `cap` times its entry price (margin of the short). Size 1/slots of the book each; USE = 0.75 of the account works as spot (the rest is margin for the shorts)."""
import numpy as np
import pandas as pd

USE = 0.75


def run(P, enter, leave, score, a, b, slots=20, maxh=72, k=1.0, side=None, px=None, cap=2.0, mx=None, hair=0.0):
    """enter/leave: bool matrices known at the close of t. score: higher first. Returns hourly returns on the account, trades."""
    so, po = px or (P.so, P.po)
    side = P.side() if side is None else side
    t0, t1 = P.idx.searchsorted(a), min(P.idx.searchsorted(b), len(P.idx))
    ret, loss, npos, tr, pos = np.zeros(t1 - t0), np.zeros(t1 - t0), np.zeros(t1 - t0, np.int16), [], {}
    can = np.isfinite(so) & np.isfinite(po)
    ent_any = (enter & np.roll(can, -1, 0)).any(1)
    for u in range(t0 + 1, t1):                                      # u = the hour whose open is traded; t = u-1 is the decision bar
        if not pos and not ent_any[u - 1]:
            continue
        r = 0.0
        for j in list(pos):
            e = pos[j]
            if np.isfinite(P.fr[u, j]) and P.fr[u, j]:
                f = P.fr[u, j] * (po[u, j] if can[u, j] else e["p"]) / e["s0"]
                e["pnl"] += f
                e["fund"] += f
                r += f
            if can[u, j]:
                x = ((so[u, j] - e["s"]) - (po[u, j] - e["p"])) / e["s0"]
                e["s"], e["p"], e["last"] = so[u, j], po[u, j], u
                e["pnl"] += x
                e["dip"] = min(e["dip"], e["pnl"])
                e["hi"] = max(e["hi"], po[u, j] / e["p0"])
                r += x
            dead = u - e["last"] > 24 * 7                            # a leg gone for a week: booked out at the last joint mark
            if (can[u, j] and (leave[u - 1, j] or u - e["t"] >= maxh or po[u - 1, j] > cap * e["p0"])) or dead or u == t1 - 1:
                r -= k * side[j]
                tr.append((P.idx[e["t"]], P.idx[u], P.syms[j], e["g0"], po[u, j] / so[u, j] - 1 if can[u, j] else np.nan, e["fund"], e["pnl"] - 2 * k * side[j], e["dip"], e["hi"], dead))
                del pos[j]
        if u < t1 - 1 and ent_any[u - 1]:
            c = [j for j in np.flatnonzero(enter[u - 1] & can[u]) if j not in pos]
            for j in sorted(c, key=lambda j: -score[u - 1, j]):
                if len(pos) >= slots:
                    break
                pos[j] = dict(t=u, last=u, s=so[u, j], p=po[u, j], s0=so[u, j], p0=po[u, j], g0=po[u, j] / so[u, j] - 1, pnl=0.0, fund=0.0, dip=0.0, hi=1.0)
                r -= k * side[j]
        if mx is not None:                                           # crash exit inside hour u, at one-minute prices
            for j in [j for j in pos if np.isfinite(mx[0][u, j])]:
                e, s1, p1 = pos.pop(j), mx[0][u, j], mx[1][u, j]
                x = ((s1 - e["s"]) - (p1 - e["p"])) / e["s0"]
                r += x - k * side[j] - hair
                tr.append((P.idx[e["t"]], P.idx[u] + pd.Timedelta(minutes=30), P.syms[j], e["g0"], p1 / s1 - 1, e["fund"], e["pnl"] + x - 2 * k * side[j] - hair, min(e["dip"], e["pnl"] + x), e["hi"], False))
        ret[u - t0], npos[u - t0] = USE * r / slots, len(pos)
        loss[u - t0] = USE / slots * sum((e["p"] - e["p0"]) / e["s0"] for e in pos.values())
    h = pd.DataFrame(dict(ret=ret, n=npos, loss=loss), P.idx[t0:t1])
    return h, pd.DataFrame(tr, columns="t out sym g_in g_out fund net dip hi dead".split())


def stats(h, tr, a=None, b=None, odd=None):
    d = h.groupby(h.index.floor("D")).agg(ret=("ret", "sum"), n=("n", "max"), act=("ret", lambda x: (x != 0).any()))
    m = np.ones(len(d), bool)
    q = np.ones(len(tr), bool)
    if odd is not None:
        m = (d.index.quarter % 2 == 1) == odd
        q = (tr.t.dt.quarter % 2 == 1) == odd
    d, tr = d[m], tr[q]
    on = d[(d.n > 0) | d.act]
    if len(tr) < 5:
        return dict(n=len(tr))
    x = on.ret
    eq = (1 + d.ret).cumprod()
    yrs = len(d) / 365.25
    w = tr.net > 0
    aw, al = tr.net[w].mean() if w.any() else 0, -tr.net[~w].mean() if (~w).any() else 0
    wk = x.resample("W").sum()
    wk = wk[wk != 0]
    return dict(n=len(tr), n_yr=len(tr) / yrs, green=(x > 0).mean() * 100, weeks=(wk > 0).mean() * 100, worst=x.min() * 100, best=x.max() * 100, win=w.mean() * 100, need=100 * al / (aw + al) if aw + al else np.nan,
                net=tr.net.mean() * 100, med=tr.net.median() * 100, hold_h=(tr.out - tr.t).dt.total_seconds().mean() / 3600, yr=(eq.iloc[-1] ** (1 / yrs) - 1) * 100, dd=(1 - eq / eq.cummax()).max() * 100,
                dip=tr.dip.min() * 100, days_on=len(on) / len(d) * 100)
