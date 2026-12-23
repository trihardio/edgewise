"""Review rebuild, claim 1, step 1: events and features from the lab's RAW downloads only (ESPN schedule rows, Binance spot hours). Own code."""
import glob
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, '../wildcard/data/')
CLUBS = 'PSG BAR JUV ACM ATM ASR CITY LAZIO PORTO SANTOS'.split()


def bars(s):
    d = pd.read_csv(D + f'fan/{s}.csv', header=None, names=['t', 'o', 'h', 'l', 'c', 'q', 'n']).drop_duplicates('t')
    d.index = pd.to_datetime(d.t // 1000, unit='s')
    d = d.sort_index()
    d.loc[d.o <= 0, ['o', 'h', 'l', 'c']] = np.nan
    return d.asfreq('h')


def kind(l, lg):
    s = (l + ' ' + lg).lower()
    if any(k in s for k in ('friendl', 'joan gamper', 'asia trophy', 'champions cup', 'world challenge')) or s.endswith(' mls'):
        return None
    if 'uefa champions league' in s:
        return 'ucl'
    if 'europa' in s or 'conference league' in s:
        return 'europa'
    if any(k in s for k in ('club world cup', 'intercontinental', 'libertadores', 'sudamericana', 'uefa super cup')):
        return 'big'
    if any(k in s for k in ('cup', 'coppa', 'coupe', 'copa', 'super', 'trophee', 'shield', 'lcup')):
        return 'cup'
    return 'league'


def events():
    r = []
    for s in CLUBS:
        for f in sorted(glob.glob(D + f'espn/{s}_*.tsv')):
            for ln in open(f, encoding='utf-8'):
                p = ln.rstrip('\n').split('\t')
                k = kind(p[2], p[3])
                if k is None or any(x in p[8] for x in ('POSTPONED', 'CANCEL', 'SCHEDULED', 'ABANDON')):
                    continue
                t = pd.Timestamp(p[1].rstrip('Z'))
                if k == 'ucl':
                    k = 'uclko' if 2 <= t.month <= 8 else 'uclgr'
                r.append((s, p[0], t, k, p[4] == 'home'))
    for f in sorted(glob.glob(D + 'f1/*.tsv')):
        for ln in open(f, encoding='utf-8'):
            p = ln.rstrip('\n').split('\t')
            r.append(('ALPINE', 'f1', pd.Timestamp(p[0] + ' ' + p[1].rstrip('Z')), 'f1', False))
    e = pd.DataFrame(r, columns='s id ko kind home'.split())
    return e.drop_duplicates(['s', 'ko']).sort_values('ko').reset_index(drop=True)


def tick_at(d, i):
    """Price step seen in the 72 hours before: smallest gap between distinct printed prices."""
    w = d.iloc[max(0, i - 72):i][['o', 'h', 'l', 'c']].values.ravel()
    p = np.unique(np.round(w[~np.isnan(w)], 8))
    return np.diff(p).min() if len(p) > 1 else np.nan


if __name__ == '__main__':
    e = events()
    B = {s: bars(s) for s in CLUBS + ['ALPINE', 'BTC']}
    btc = B['BTC']
    out = []
    for x in e.itertuples():
        d = B[x.s]
        h = x.ko.floor('h')
        if h not in d.index:
            continue
        i = d.index.get_loc(h)
        if i < 720 or i + 24 >= len(d) or np.isnan(d.o.iloc[i]):
            continue
        o, j, q = d.o.iloc[i], btc.index.get_loc(h), d.q.fillna(0).values
        f = lambda k: d.o.iloc[i + k] / o - 1
        g = lambda k: btc.o.iloc[j + k] / btc.o.iloc[j] - 1
        r = lambda k: (o / d.o.iloc[i - k] - 1) - (btc.o.iloc[j] / btc.o.iloc[j - k] - 1)
        out.append(dict(s=x.s, id=x.id, ko=x.ko, h=h, kind=x.kind, home=x.home, o=o, f6=f(6), f24=f(24), b6=g(6), b24=g(24), r24=r(24), r72=r(72),
                        v24=q[i - 24:i].sum(), v30=q[i - 720:i].sum() / 30, tick=tick_at(d, i), up=d.h.iloc[i:i + 25].max() / o - 1))
    E = pd.DataFrame(out)
    E.to_parquet(os.path.join(HERE, 'data/fan_E.parquet'))
    print(len(e), len(E))
    print(E.groupby(E.ko.dt.year).agg(n=('f6', 'size'), f6=('f6', 'mean'), f24=('f24', 'mean'), b6=('b6', 'mean')).round(4))
    E['x6'], E['x24'] = E.f6 - E.b6, E.f24 - E.b24
    print(E.groupby('kind')[['x6', 'x24']].agg(['mean', 'size']).round(4).to_string())
    print('t6', E.x6.mean() / E.x6.std() * len(E)**.5, 't24', E.x24.mean() / E.x24.std() * len(E)**.5)
    print('tick/price median', (E.tick / E.o).groupby(E.ko.dt.year).median().round(5).to_dict())
    print({s: int(B[s].o.isna().sum()) for s in B})
