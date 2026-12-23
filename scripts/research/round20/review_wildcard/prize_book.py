"""Review rebuild, claim 3: start and end hours of coin prizes from raw notices (Binance texts, Bybit activity list), own parser and book."""
import html
import itertools
import os
import re

import numpy as np
import pandas as pd

from fade import *
from up_ev import D, DT, to_ts

WORD = re.compile(r'tournament|competition|voucher|creatorpad|quiz|prize|share|puzzle|trade to|reward|grab|win ', re.I)
NOT = re.compile(r'launchpad|ido\b|megadrop|launchpool|staking|referral|p2p|card|nft|learn|fiat|copy trading|concluded|winner|result', re.I)
AMB = set('AI ID U T S G W ME VIP APR APY UK EU API USD WIN ONE SUN GAS FUN HOT KEY ACE HIGH MOVE PEOPLE REAL SUPER POWER PORTAL A B C D F H M Q X Y Z IO HOME LIVE NEW BNB BTC ETH USDC TRY EUR CAKE NOT OG DATA FOR UP DOWN NFT NFTS P2P SOL XRP ADA'
          ' IN TO ON OF AND THE USDT WEB3 TRADE EARN BANK NIGHT MAJOR PRIME LAYER'.split())
COINS = {re.sub(r'^(1000000|10000|1000|1M)', '', s[:-4]) for s in (BN | BY) if s.endswith('USDT')}


def ticker(t):
    a = [x for x in re.findall(r'\(([A-Z0-9]{2,12})\)|\$([A-Z0-9]{2,12})\b|\b([A-Z0-9]{2,12})/USDT', t) for x in x if x]
    a = [x for x in a if x in COINS and x not in ('USDT', 'USDC', 'BNB', 'BTC', 'ETH')]
    if not a:
        a = [x for x in re.findall(r'\b[A-Z][A-Z0-9]{1,11}\b', t) if x in COINS and x not in AMB]
    return list(dict.fromkeys(a))


def events():
    r, seen = [], set()
    nob = 0
    for c in ('93', '48', '49', '128'):
        for ln in open(D + f'notice/{c}.tsv', encoding='utf-8'):
            p = ln.rstrip('\n').split('\t')
            if p[2] in seen or not WORD.search(p[3]) or NOT.search(p[3]):
                continue
            seen.add(p[2])
            k = ticker(p[3])
            if not k or len(k) > 3:
                continue
            f = D + f'notice/body/{p[2]}.txt'
            if not os.path.exists(f):
                nob += 1
                continue
            b = html.unescape(open(f, encoding='utf-8').read().split('\n', 2)[-1]).replace('|', ' ').replace('\xa0', ' ')
            ts = [to_ts(m) for m in DT.finditer(b)]
            ts = [t for t in ts if t is not None]
            if len(ts) < 2 or ts[1] <= ts[0]:
                continue
            r += [('binance', x, pd.Timestamp(int(p[1]), unit='ms'), ts[0], ts[1], p[3]) for x in k]
    print('Binance prize titles without a text on disk', nob)
    for ln in open(D + 'bybit/latest_activities.tsv', encoding='utf-8'):
        p = ln.rstrip('\n').split('\t')
        if len(p) < 6 or p[2] in ('0', '') or p[3] in ('0', '') or not WORD.search(p[5]) or NOT.search(p[5]):
            continue
        k = ticker(p[5])
        if k and len(k) <= 3:
            r += [('bybit', x, pd.Timestamp(int(p[1]), unit='ms'), pd.Timestamp(int(p[2]), unit='ms'), pd.Timestamp(int(p[3]), unit='ms'), p[5]) for x in k]
    e = pd.DataFrame(r, columns='ven coin pub t0 t1 title'.split()).drop_duplicates(['ven', 'coin', 't0', 't1'])
    n = e.t1 - e.t0
    e = e[(n > pd.Timedelta('12h')) & (n < pd.Timedelta('90D'))]
    a = e.assign(t=np.maximum(e.t0, e['pub']), kind='start')
    a = a[a.t - a.t0 < pd.Timedelta('24h')]
    z = e.assign(t=e.t1, kind='end')
    z = z[z.t > z['pub'] + pd.Timedelta('2h')]
    return pd.concat([a, z]).sort_values('t', kind='stable').reset_index(drop=True)


def dedupe(E, m, gap=48):
    last, keep = {}, np.zeros(len(E), bool)
    for i in np.flatnonzero(m):
        s, h = E.sym.values[i], E.h.values[i]
        if s in last and h - last[s] < gap:
            continue
        last[s], keep[i] = h, True
    return keep


ST = list(itertools.product(('start', 'end', 'both'), (9999, 180, 60), (48, 96, 168), ('be', 'alt', 'no'), ('eq', 'vol')))


def w_of(E, st):
    k, age, hold, hedge, size = st
    w = np.full(len(E), .15) if size == 'eq' else np.minimum(.15 * .06 / np.maximum(E.vol.values, .005), .2)
    return E['k_' + k].values & (E.age < age).values, hold, hedge, w


if __name__ == '__main__':
    e = events()
    print('raw events', len(e), e.groupby(['ven', 'kind']).size().to_dict())
    E = facts(e[~e.coin.isin(['BTC', 'ETH', 'BNB', 'USDC'])], gap=0)
    for k in ('start', 'end', 'both'):
        E['k_' + k] = dedupe(E, np.ones(len(E), bool) if k == 'both' else (E.kind == k).values)
    E.to_parquet(HERE + '/data/prize_facts.parquet')
    B = E[E.k_both].reset_index(drop=True)
    print('by year', B.groupby(B.t.dt.year).size().to_dict(), 'young', (B.age < 180).sum())
    for nm, q in [('all', B), ('young <180', B[B.age < 180]), ('young <60', B[B.age < 60]), ('old', B[B.age >= 180]), ('young start', E[E.k_start & (E.age < 180)]), ('young end', E[E.k_end & (E.age < 180)]),
                  ('young Binance', B[(B.age < 180) & (B.ven == 'binance')]), ('young Bybit', B[(B.age < 180) & (B.ven == 'bybit')])]:
        print(nm, '96 be', tstat(each(q, 96, 'be'), q.t.dt.normalize().values))
    q = B[B.age < 180]
    v = each(q, 96, 'be')
    print('young by year', {int(y): (round(np.nanmean(v[(q.t.dt.year == y).values]) * 100, 2), int((q.t.dt.year == y).sum())) for y in sorted(q.t.dt.year.unique())})
    R, _ = run(E, ST, w_of)
    R.to_parquet(HERE + '/data/prize_R.parquet')
    Y = range(2023, 2027)
    r, pk = roll(R, Y)
    print('ROLLING', stats(r))
    print('picks', pk[2025][:3], pk[2026][:3])
    r.rename('ret').to_csv(HERE + '/data/prize_mine.csv', index_label='date')
    x = r[r.index.year != 2025]
    print('without 2025', stats(x))
    print('all 162', stats(R.loc['2023':].mean(axis=1)))
    print('2x costs', stats(roll(run(E, ST, w_of, cx=2)[0], Y)[0]))
    print('1 h late', stats(roll(run(E, ST, w_of, lag=1)[0], Y)[0]))
