"""Review rebuild, claims 2 and 3: one engine for "short the coin at hour H, hedge it, close N hours later". Own code, written before opening fades.py."""
import itertools
import os

import numpy as np
import pandas as pd

import px

HERE = px.HERE
DAYS = pd.date_range('2019-12-01', '2026-12-21')
SLIP = dict(zip(zip(px.C.exchange, px.C.symbol), px.C.slip))
ALIAS = dict(LUNA='LUNA2USDT', LUNC='1000LUNCUSDT', BABY1='BABYUSDT', XEC='1000XECUSDT', SHIB='1000SHIBUSDT', PEPE='1000PEPEUSDT', FLOKI='1000FLOKIUSDT', BONK='1000BONKUSDT', LUNA2='LUNA2USDT', SATS='1000SATSUSDT', RATS='1000RATSUSDT')
BN, BY = px.names()


def find(coin, t):
    if coin == 'LUNA' and t < pd.Timestamp('2022-05-28'):
        return ('LUNAUSDT', 'binance')
    for s in (ALIAS.get(coin), coin + 'USDT', '1000' + coin + 'USDT', '1000000' + coin + 'USDT', '1M' + coin + 'USDT'):
        if s and s in BN:
            return (s, 'binance')
    for s in (coin + 'USDT', '1000' + coin + 'USDT', '10000' + coin + 'USDT'):
        if s in BY:
            return (s, 'bybit')
    return None


def hour(t):
    return int(np.ceil((t - px.IX[0]) / pd.Timedelta('1h')))


def facts(E, gap=48):
    """E: coin, t (event time), ven. Adds the perp, entry hour and what is known at it. One event per coin per `gap` hours."""
    avg = np.cumsum(px.average())
    out, why = [], dict(noperp=0, nobar=0, thin=0, twin=0)
    last = {}
    for x in E.sort_values('t').itertuples():
        f = find(x.coin, x.t)
        if f is None:
            why['noperp'] += 1
            continue
        h = hour(x.t)
        o, fu, q = px.perp(*f)
        if h < 400 or h >= px.NH or not np.isfinite(o[h]) or not np.isfinite(o[h - 72]):
            why['nobar'] += 1
            continue
        dv = np.nansum(q[h - 168:h]) / 7
        if dv < 1e6:
            why['thin'] += 1
            continue
        if f[0] in last and h - last[f[0]] < gap:
            why['twin'] += 1
            continue
        last[f[0]] = h
        w = o[max(0, h - 336):h + 1]
        lr = np.diff(np.log(w[np.isfinite(w)]))
        first = np.flatnonzero(np.isfinite(o))[0]
        out.append({**x._asdict(), 'sym': f[0], 'pv': f[1], 'h': h, 'dv': dv, 'run': o[h] / o[h - 72] - 1 - (avg[h - 1] - avg[h - 73]), 'vol': lr.std() * 24**.5, 'age': (h - first) / 24,
                    'slip': SLIP.get((f[1], f[0]), .001)})
    print('events kept', len(out), why)
    return pd.DataFrame(out).drop(columns='Index')


BTC, ETH = px.perp('BTCUSDT'), px.perp('ETHUSDT')
A15 = px.alt15()


def path(sym, pv, h, n, hedge, slip, lag=0, cx=1.0):
    """hourly profit per unit of short, costs on the first and last hour. A dead coin is closed at its last bar."""
    h = h + lag
    e = min(h + n, px.NH - 1)
    o, fu, _ = px.perp(sym, pv)
    p = pd.Series(o[h:e + 1]).ffill().values.astype(float)
    if len(p) < 2 or not np.isfinite(p[0]):
        return None
    y = -(np.diff(p) / p[0]) + fu[h + 1:e + 1] * p[1:] / p[0]
    if hedge == 'be':
        for z, zf, _ in (BTC, ETH):
            b = z[h:e + 1].astype(float)
            y = y + .5 * (np.diff(b) / b[0] - zf[h + 1:e + 1] * b[1:] / b[0])
    elif hedge == 'alt':
        y = y + A15[0][h:e] - A15[1][h + 1:e + 1]
    c = (.0005 + slip + (0 if hedge == 'no' else .0007)) * cx
    y[0] -= c
    y[-1] -= c
    return y


def run(E, sts, w_of, lag=0, cx=1.0, keep=False):
    """daily returns of every setting; gross of the coin leg at most 1x, first come first served"""
    H, out, tr = np.zeros(px.NH), {}, {}
    cache = {}
    for st in sts:
        mask, hold, hedge, wt = w_of(E, st)
        g, pnl, T = np.zeros(px.NH + 400), np.zeros(px.NH), []
        for i in np.flatnonzero(mask):
            h = E.h.values[i] + lag
            w = min(wt[i], 1 - g[h])
            if w <= .001:
                continue
            k = (i, hold, hedge)
            if k not in cache:
                cache[k] = path(E.sym.values[i], E.pv.values[i], E.h.values[i], hold, hedge, E.slip.values[i], lag, cx)
            y = cache[k]
            if y is None:
                continue
            pnl[h:h + len(y)] += w * y
            g[h:h + len(y)] += w
            T.append((i, w, y.sum()))
        out[st] = pd.Series(pnl.reshape(-1, 24).sum(1), index=DAYS)
        tr[st] = T
    return pd.DataFrame(out), tr


def sharpe(r):
    s = r.std()
    return r.mean() / s * 365**.5 if s > 0 else -9


def roll(R, years, n=5, since='2020-01-01'):
    parts, picks = [], {}
    for y in years:
        past = R[(R.index >= since) & (R.index < f'{y}-01-01')]
        s = past.apply(sharpe).sort_values(ascending=False)
        picks[y] = list(s.index[:n])
        parts.append(R.loc[str(y), picks[y]].mean(axis=1))
    return pd.concat(parts), picks


def stats(r):
    eq = (1 + r).cumprod()
    c = eq.iloc[-1]**(365.25 / len(r)) - 1
    return f"{c*100:.1f}% a year, Sharpe {sharpe(r):.2f}, worst fall {(1 - eq/eq.cummax()).max()*100:.1f}%, " + ' '.join(f'{y}:{((1+x).prod()-1)*100:+.1f}' for y, x in r.groupby(r.index.year))


# ---- upgrade fade ----
UP = list(itertools.product(('all', 'run>0', 'run>3', 'run<10', 'dv10'), (12, 24, 48, 96, 168), ('be', 'alt', 'no'), ('eq', 'vol')))


def up_w(E, st):
    f, hold, hedge, size = st
    m = dict(all=E.dv > 0, **{'run>0': E.run > 0, 'run>3': E.run > .03, 'run<10': E.run < .10, 'dv10': E.dv > 1e7})[f].values
    w = np.full(len(E), .25) if size == 'eq' else np.minimum(.25 * .06 / np.maximum(E.vol.values, .005), .3)
    return m, hold, hedge, w


def each(E, hold, hedge, cx=1.0, lag=0):
    v = np.array([np.nan if (p := path(a, b, c, hold, hedge, s, lag, cx)) is None else p.sum() for a, b, c, s in zip(E.sym, E.pv, E.h, E.slip)])
    return v


def tstat(v, d):
    k = np.isfinite(v)
    x = pd.Series(v[k]).groupby(np.asarray(d)[k]).mean()
    return f'{np.nanmean(v)*100:+.2f}% (n {k.sum()}, days {len(x)}, t by day {x.mean()/x.std()*len(x)**.5:.1f}, median {np.nanmedian(v)*100:+.2f}, win {np.nanmean(v[k]>0)*100:.0f}%)'
