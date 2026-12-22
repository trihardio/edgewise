"""Funding carry: buy the coin on spot, short the same amount of its perp, collect what leveraged longs pay. No price bet.

Daily bars, both legs traded at the 00:00 UTC open. Enter when the mean daily funding of the last N closed days is above
`hi`, leave when the last 3 days' mean is below `lo` or after `maxd` days. One trade a coin. Costs a side: spot taker 0.10% + perp taker
0.05% + slippage on BOTH legs (2 bps majors, 10 bps the rest). A position opened at 00:00 does not earn that stamp.
P&L in % of one leg. Usage: carry.py design|sealed"""
import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1] / "round16/p2_crypto")]
import book as K  # noqa: E402
import lib  # noqa: E402

SPOT = HERE.parents[3] / "data/cache/binance_vision/spot_1d"


def load(end):
    P = K.E.load()
    fp = K.fund_pnl(P)
    cols = [c for c in P["close"] if c.startswith("binance:")]
    so, sq = {}, {}
    for c in cols:
        name = c[8:-4]
        for b in [name] + [name.removeprefix(p) for p in ("1000000", "1000", "1M") if name.startswith(p) and len(name) > len(p)]:
            f = SPOT / f"{b}USDT.parquet"
            if f.exists():
                d = pd.read_parquet(f, columns=["open", "quote_volume"])
                d.index = pd.DatetimeIndex(d.index).tz_localize("UTC") if d.index.tz is None else d.index
                so[c], sq[c] = d.open * (1 if b == name else {"1000000": 1e6, "1000": 1e3, "1M": 1e6}[name.removesuffix(b)]), d.quote_volume
                break
    i = P["close"].index[P["close"].index < end]
    so, sq = (pd.DataFrame(x).reindex(i).astype(float) for x in (so, sq))
    cols = list(so.columns)
    cut = lambda d: d.reindex(index=i, columns=cols)  # noqa: E731
    return dict(po=cut(P["open"]), so=so, sig=cut(P["fund"]), pay=cut(fp).fillna(0), pq=cut(P["qv"]), sq=sq)


def trades(D, N, hi, lo, maxd, min_qv=2e6):
    po, so, pay = (D[k].to_numpy() for k in ("po", "so", "pay"))
    mean = D["sig"].rolling(N, min_periods=N).mean().shift(1).to_numpy()          # known before the day's open
    m3 = D["sig"].rolling(3, min_periods=2).mean().shift(1).to_numpy()
    liq = ((D["pq"].rolling(30, min_periods=20).median() >= min_qv) & (D["sq"].rolling(30, min_periods=20).median() >= min_qv / 4)).shift(1, fill_value=False).to_numpy()
    basis = po / so - 1
    out = []
    for j, c in enumerate(D["po"].columns):
        side = 1.5e-3 + 2 * lib.SLIP[lib.coin_class(c[8:])]
        t = 0
        while t < len(po) - 1:
            if not (liq[t, j] and mean[t, j] > hi and np.isfinite(basis[t, j]) and abs(basis[t, j]) < .05):
                t += 1
                continue
            e, u = t, t + 1
            got = pay[t, j]
            path = 0.0
            while u < len(po) - 1 and u - e < maxd and np.isfinite(po[u, j]) and np.isfinite(so[u, j]) and not m3[u, j] < lo:
                path = min(path, so[u, j] / so[e, j] - po[u, j] / po[e, j] + got)
                got += pay[u, j]
                u += 1
            if not (np.isfinite(po[u, j]) and np.isfinite(so[u, j])):              # one leg stopped trading: last day with both
                while u > e and not (np.isfinite(po[u, j]) and np.isfinite(so[u, j])):
                    u -= 1
            g = so[u, j] / so[e, j] - po[u, j] / po[e, j]
            out.append((D["po"].index[e], D["po"].index[u], c[8:], g, got, 2 * side, path))
            t = u + 1
    return pd.DataFrame(out, columns="t out sym basis fund cost dip".split())


def show(tr, a, b, k=1.0, stake=.05, slots=20):
    x = tr[(tr.t >= a) & (tr.t < b)].copy()
    if len(x) < 20:
        return None
    x["net"] = x.basis + x.fund - k * x.cost
    w = x.net > 0
    yrs = (pd.Timestamp(b) - pd.Timestamp(a)).days / 365.25
    aw, al = x.net[w].mean(), -x.net[~w].mean() if (~w).any() else 0
    eq, busy, pts = 1.0, [], []
    for q in x.sort_values(["t", "fund"]).itertuples():
        for z in sorted(z for z in busy if z[0] <= q.t):
            eq += z[1]
            pts.append((z[0], eq))
        busy = [z for z in busy if z[0] > q.t]
        if len(busy) < slots:
            busy.append((q.out, eq * stake * q.net))
    for z in sorted(busy):
        eq += z[1]
        pts.append((z[0], eq))
    s = pd.Series([v for _, v in pts])
    return dict(n_yr=len(x) / yrs, win=w.mean() * 100, need=100 * al / (aw + al), net=x.net.mean() * 100, med=x.net.median() * 100, days=(x.out - x.t).dt.days.mean(),
                acct=(eq ** (1 / yrs) - 1) * 100, dd=(1 - s / s.cummax()).max() * 100, worst=x.net.min() * 100)


if __name__ == "__main__":
    U = lambda s: pd.Timestamp(s, tz="UTC")  # noqa: E731
    D = load(U("2024-01-01"))
    print("coins with both legs", D["po"].shape[1])
    rows = []
    for N, hi, lo, maxd in itertools.product((3, 7), (.0005, .001, .002), (0.0, .0003), (30, 90)):
        tr = trades(D, N, hi, lo, maxd)
        o = tr[tr.t.dt.quarter % 2 == 1]
        r = show(tr, U("2020-09-01"), U("2024-01-01"))
        r2 = show(tr, U("2020-09-01"), U("2024-01-01"), 2.0)
        if r:
            y = (tr.basis + tr.fund - tr.cost).groupby(tr.t.dt.year).agg(lambda v: (v > 0).mean() * 100)
            rows.append(dict(N=N, hi=hi * 100, lo=lo * 100, maxd=maxd, **r, net2x=r2["net"], win_odd=((o.basis + o.fund - o.cost) > 0).mean() * 100, by_year=" ".join(f"{v:.0f}" for v in y)))
    t = pd.DataFrame(rows)
    t.to_csv(HERE / "carry_design.csv", index=False)
    print(t.sort_values("acct", ascending=False).round(2).head(12).to_string(index=False))
    print("versions", len(t))
