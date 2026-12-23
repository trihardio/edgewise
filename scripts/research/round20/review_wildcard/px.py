"""Review: hourly perp opens, funding and dollar volume for any coin. Binance archive files first (all 657 perps, dead ones too), then the statarb lab's
panel for Bybit-only coins and November 2026, then December's bars. Hour 0 = 2019-12-01 00:00 UTC."""
import os
from functools import lru_cache

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, '../../../..')
S = os.path.join(HERE, '../statarb/data/')
IX = pd.date_range('2019-12-01', '2026-12-21 23:00', freq='h')
NH, NP = len(IX), len(pd.date_range('2019-12-01', '2026-11-30 23:00', freq='h'))
C = pd.read_csv(S + 'coins.csv')
ROW = {(e, s): i for i, (e, s) in enumerate(zip(C.exchange, C.symbol))}
MM = {f: np.load(S + f + '.npy', mmap_mode='r') for f in ('open', 'fund', 'qv')}
_dec = None


def dec():
    global _dec
    if _dec is None:
        _dec = pd.read_parquet(os.path.join(R, 'scripts/research/round19/ml_crypto/data/dec_h.parquet'), columns=['open', 'qv'])
    return _dec


def names():
    b = {f[:-8] for f in os.listdir(os.path.join(R, 'data/cache/binance_vision/perp_1h')) if f.endswith('.parquet')}
    return b | set(C.symbol[C.exchange == 'binance']), set(C.symbol[C.exchange == 'bybit'])


@lru_cache(None)
def perp(sym, ven='binance'):
    """opens, funding (rate stamped at that hour), hourly dollar volume"""
    o, f, q = (np.full(NH, np.nan, np.float32) for _ in range(3))
    f[:] = 0
    i = ROW.get((ven, sym))
    if i is not None:
        o[:NP], f[:NP], q[:NP] = MM['open'][i], np.nan_to_num(MM['fund'][i]), MM['qv'][i]
    elif ven == 'binance':
        p = os.path.join(R, f'data/cache/binance_vision/perp_1h/{sym}.parquet')
        if not os.path.exists(p):
            return None
        d = pd.read_parquet(p, columns=['open', 'quote_volume'])
        d.index = d.index.tz_localize(None)
        d = d[~d.index.duplicated()].reindex(IX)
        o[:], q[:] = d.open.values, d.quote_volume.values
        for k in ('funding', 'funding_archive'):
            g = os.path.join(R, f'data/cache/binance_vision/{k}/{sym}.parquet')
            if os.path.exists(g):
                z = pd.read_parquet(g).rate
                z.index = z.index.tz_localize(None).round('h')
                f[:] = z.groupby(level=0).sum().reindex(IX).fillna(0).values
                break
    else:
        return None
    if ven == 'binance':
        try:
            d = dec().loc[sym]
            d = d.set_axis(d.index.tz_localize(None)).reindex(IX[NP:])
            o[NP:], q[NP:] = d.open.values, d.qv.values
        except KeyError:
            pass
    o[o <= 0] = np.nan
    return o, f, q


def average():
    """hourly return of the average coin: equal weights over perps that traded over $1M on the day before"""
    p = os.path.join(HERE, 'data/avg.npy')
    if os.path.exists(p):
        return np.load(p)
    a, n = np.zeros(NH), np.zeros(NH)
    for s in C.symbol[(C.exchange == 'binance') & (C.cls != 'stable')]:
        o, _, q = perp.__wrapped__(s)
        r = np.zeros(NH)
        r[:-1] = o[1:] / o[:-1] - 1
        dv = np.nan_to_num(q).reshape(-1, 24).sum(1)
        ok = np.repeat(np.r_[False, dv[:-1] > 1e6], 24) & np.isfinite(r) & (np.abs(r) < .8)
        a[ok] += r[ok]
        n[ok] += 1
    m = np.where(n > 5, a / np.maximum(n, 1), 0)
    np.save(p, m)
    return m


def alt15():
    """hourly return and funding of the 15 most traded alts (14-day median, known the day before), reset daily"""
    p = os.path.join(HERE, 'data/alt15.npz')
    if os.path.exists(p):
        z = np.load(p)
        return z['r'], z['f']
    k = C[(C.exchange == 'binance') & (C.cls != 'stable') & ~C.symbol.str.contains('^(?:BTC|ETH|USDC|BUSD|PAXG|XAU|XAG|BTCDOM|DEFI|FDUSD|TUSD)')].symbol.tolist()
    dv = np.stack([np.nan_to_num(perp.__wrapped__(s)[2]).reshape(-1, 24).sum(1) for s in k])
    med = pd.DataFrame(dv.T).rolling(14, min_periods=10).median().shift(1).fillna(0).values
    top = np.argsort(-med, 1)[:, :15]
    r, f, n = np.zeros(NH), np.zeros(NH), np.zeros(NH)
    for c in np.unique(top[20:]):
        o, fu, _ = perp.__wrapped__(k[c])
        x = np.zeros(NH)
        x[:-1] = o[1:] / o[:-1] - 1
        use = np.repeat((top == c).any(1) & (med[:, c] > 0), 24) & np.isfinite(x)
        r[use] += x[use]
        f[use] += fu[use]
        n[use] += 1
    r, f = r / np.maximum(n, 1), f / np.maximum(n, 1)
    np.savez(p, r=r, f=f)
    return r, f


if __name__ == '__main__':
    a = average()
    r, f = alt15()
    y = IX.year
    print('average coin by year %', {int(k): round(a[y == k].sum() * 100) for k in range(2020, 2027)})
    print('alt15 by year %', {int(k): round(r[y == k].sum() * 100) for k in range(2020, 2027)}, 'funding', {int(k): round(f[y == k].sum() * 100, 1) for k in range(2020, 2027)})
    # check the panel against the archive files on five coins
    for s in ('ADAUSDT', 'LUNA2USDT', 'INJUSDT', 'SEIUSDT', 'KAVAUSDT'):
        d = pd.read_parquet(os.path.join(R, f'data/cache/binance_vision/perp_1h/{s}.parquet'), columns=['open']).open
        d.index = d.index.tz_localize(None)
        o = pd.Series(perp(s)[0], index=IX)
        j = pd.concat([o, d[~d.index.duplicated()]], axis=1, join='inner').dropna()
        print(s, len(j), 'largest gap to the archive', round(float((j.iloc[:, 0] / j.iloc[:, 1] - 1).abs().max()), 6), 'missing hours inside', int(o[o.first_valid_index():o.last_valid_index()].isna().sum()))
