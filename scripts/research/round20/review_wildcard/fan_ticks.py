"""Review rebuild, claim 1, step 2: fills from the raw trade prints. One row per match: what sellers got and buyers paid, and how much traded."""
import glob
import os
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))


def vwap(L, w, side, a=0, b=600):
    x = [(float(l[2]), float(l[3])) for l in L if l[0] == w and l[4] == side and a <= int(l[1]) < b]
    q = sum(v for _, v in x)
    return (sum(p * v for p, v in x) / q, sum(p * v for p, v in x)) if q else (float('nan'), 0.0)


rows = []
for folder in sys.argv[1:]:
    for f in sorted(glob.glob(os.path.join(HERE, folder, '*-*.tsv'))):
        s, k = os.path.basename(f)[:-4].split('-')
        L = [l.rstrip('\n').split('\t') for l in open(f, encoding='utf-8')]
        L = [l for l in L if len(l) == 5]
        r = dict(s=s, ko=pd.Timestamp(int(k), unit='s'), n0=sum(l[0] == '0' for l in L))
        r['sell'], r['sellq'] = vwap(L, '0', 'S')
        r['askb'], _ = vwap(L, '0', 'B')
        for h in '6', '24':
            r['buy' + h], r['buyq' + h] = vwap(L, h, 'B')
            r['bid' + h], _ = vwap(L, h, 'S')
            r['wide' + h], _ = vwap(L, h, 'B', 0, 1800)
            r['n' + h] = sum(l[0] == h for l in L)
        rows.append(r)
T = pd.DataFrame(rows)
T.to_parquet(os.path.join(HERE, 'data/fan_T.parquet'))
g = T.groupby(T.ko.dt.year)
print(pd.DataFrame(dict(n=g.size(), no_sell=g.sell.apply(lambda x: x.isna().sum()), no_buy6=g.buy6.apply(lambda x: x.isna().sum()),
                        no_buy24=g.buy24.apply(lambda x: x.isna().sum()), full0=g.n0.apply(lambda x: (x >= 1000).sum()), full6=g.n6.apply(lambda x: (x >= 1000).sum()),
                        sellq_med=g.sellq.median(), buyq6_med=g.buyq6.median(),
                        half_spread=((T.askb - T.sell) / T.sell / 2).groupby(T.ko.dt.year).median())).round(5).to_string())
