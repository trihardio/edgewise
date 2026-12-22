"""Edge map: python map.py TOP H1,H2,..  -> out/map_top{TOP}.csv"""
import sys

import hx
import numpy as np
import pandas as pd


def features(P, r, beta, resid, sig):
    qv, tk, c = P["quote_volume"], P["taker"], P["close"]
    net = (2 * tk - 1) * qv
    imb = {n: hx.rsum(net, n) / hx.rsum(qv, n) for n in (1, 4, 24, 168)}
    yield "tk1", imb[1]
    yield "tk4", imb[4]
    yield "tk24", imb[24]
    yield "tk168", imb[168]
    yield "tk4_chg", imb[4] - imb[168]
    yield "tk24_chg", imb[24] - imb[168]
    fs = P["fund"].where(P["fund"].notna())
    last = fs.ffill(limit=8)
    yield "fund_last", last
    f3 = hx.rsum(P["fund"].fillna(0), 72)
    yield "fund72", f3
    yield "fund_chg", hx.rsum(P["fund"].fillna(0), 24) * 3 - f3
    b = r["binance:BTCUSDT"]
    for n in (1, 4, 24, 72, 168):
        yield f"res{n}", hx.rsum(resid, n)
    for n in (1, 4, 24):
        yield f"lag{n}", beta.mul(hx.rsum(b, n), axis=0) - hx.rsum(r, n)
    lq = np.log(hx.rsum(qv, 4) / (qv.rolling(168, min_periods=100).mean() * 4))
    yield "vshock4", lq
    z4 = hx.rsum(resid, 4) / (sig * 2)
    yield "vshock_quiet", lq.where(z4.abs() < .5)
    yield "vshock_up", lq.where(z4 > 1)
    yield "vshock_dn", lq.where(z4 < -1)
    v24, v168 = resid.rolling(24, min_periods=20).std(), resid.rolling(168, min_periods=100).std()
    yield "compress", v24 / v168
    yield "vol168", v168
    yield "max24", resid.rolling(24, min_periods=20).max()
    hi, lo = P["high"].rolling(24, min_periods=20).max(), P["low"].rolling(24, min_periods=20).min()
    yield "clv24", (c - lo) / (hi - lo)
    yield "hi168", c / P["high"].rolling(168, min_periods=100).max()
    # same hour of the next bar on past days: bar t+1 has the hour of bar t-23
    nxt = resid.shift(23)
    yield "same_hr7", sum(nxt.shift(24 * k).fillna(0) for k in range(7))
    yield "same_hr20", sum(nxt.shift(24 * k).fillna(0) for k in range(20))
    # flow that did not move price: taker buying ranked against return
    yield "absorb24", imb[24].rank(axis=1, pct=True) - hx.rsum(resid, 24).rank(axis=1, pct=True)


if __name__ == "__main__":
    top, hs = int(sys.argv[1]), [int(x) for x in sys.argv[2].split(",")]
    P = hx.load()
    r, beta, resid, sig = hx.base(P)
    U = hx.universe(P, top)
    U.loc[U.index < hx.START] = False
    print("universe mean size", U[U.index >= hx.START].sum(axis=1).mean().round(0))
    Y = {h: hx.fwd(P, h) for h in hs}
    rows = []
    for nm, X in features(P, r, beta, resid, sig):
        X = X.astype(np.float32)
        for h in hs:
            s, T, B = hx.rowstats(X, Y[h], U, 15 if nm.startswith("vshock_") else 25)
            s = s.dropna()
            ls = (s.top - s.bot) * 100
            tr = hx.turn(T, B, h)
            cost = .60 * tr
            o = hx.odd(ls.index)
            rows.append((nm, h, s.ic.mean(), hx.tw(s.ic), ls.mean(), hx.tw(ls), ls[o].mean(), ls[~o].mean(), (s.top - s.avg).mean() * 100,
                         (s.avg - s.bot).mean() * 100, tr, cost, abs(ls.mean()) / cost,
                         " ".join(f"{v:+.2f}" for v in ls.groupby(ls.index.year).mean())))
    t = pd.DataFrame(rows, columns="feature h ic t_ic ls% t_ls ls_odd ls_even top-avg avg-bot turn cost% edge/cost by_year".split())
    t.to_csv(hx.HERE / f"out/map_top{top}_{'-'.join(map(str, hs))}.csv", index=False)
