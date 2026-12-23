"""Review, claim 1, step 4: stresses on the rebuilt book."""
import os

import numpy as np
import pandas as pd

import fan_book as F

ROOT = os.path.join(F.HERE, '../../../..')
E, X = F.load()
P = F.ridge(E, X)
lab, true = F.allowed(E, F.SINCE), F.allowed(E, F.TRUE)
Y = (2024, 2025, 2026)
# 1. is the bar estimate honest where prints exist?
for h in (6, 24):
    b = E[f'buy{h}'].fillna(E[f'wide{h}'])
    half = np.maximum(E.tick / E.o / 2, .0003)
    est = 1 - (1 - E[f'y{h}']) * (1 + half) / (1 - half)
    k = E.sell.notna() & b.notna()
    k2 = k & (P[h] - F.cost(E, h) > 0)
    d = (1 - b / E.sell) - est
    print(f'{h} h, prints minus bar estimate: all {d[k].mean()*100:.2f}% ({k.sum()}), chosen {d[k2].mean()*100:.2f}% ({k2.sum()}), chosen real {(1 - b/E.sell)[k2].mean()*100:.2f}%')
r0, held, g = F.book(E, P, lab, Y, start='2024-01-19')
t = held.sum(1) > 0
pnl = (held * np.c_[g[6], g[24]]).sum(1)
d = pd.Series(pnl[t], index=E.ko[t].dt.normalize()).groupby(level=0).sum().sort_values()
print('sum %', round(pnl.sum() * 100, 1), 'best 10 days', round(d[-10:].sum() * 100, 1), 'of', len(d), 'days; day t', round(d.mean() / d.std() * len(d)**.5, 2))
print('by token', (pd.Series(pnl[t] * 100, index=E.s[t]).groupby(level=0).agg(['sum', 'size'])).round(1).T.to_dict())
print('by kind', (pd.Series(pnl[t] * 100, index=E.kind[t]).groupby(level=0).agg(['sum', 'size'])).round(1).T.to_dict())
for nm, mask in [('without PSG', E.s != 'PSG'), ('without UCL knock-outs', E.kind != 'uclko')]:
    print(nm, F.stats(F.book(E, P, lab & mask.values, Y, start='2024-01-19')[0]))
# 2. one more tick a side (the size eats the first level), and a wide choice of ridge penalties
E2 = E.copy()
step = (E.tick / E.o).fillna(0)
E2['sell'], E2['buy6'], E2['buy24'] = E.sell * (1 - step), E.buy6 * (1 + step), E.buy24 * (1 + step)
E2['wide6'], E2['wide24'] = E.wide6 * (1 + step), E.wide24 * (1 + step)
print('one tick worse a side', F.stats(F.book(E2, P, lab, Y, start='2024-01-19')[0]))
print('  same, $5,000', F.stats(F.book(E2, P, lab, Y, start='2024-01-19', cash=5000)[0]))
for pen in (10, 1000):
    print('penalty', pen, F.stats(F.book(E, F.ridge(E, X, pen), lab, Y, start='2024-01-19')[0]))
# 3. today's dollar caps in every year: what the borrow limit is worth now
last = {s: F.bars(s).c.iloc[-1] if hasattr(F, 'bars') else None for s in F.SINCE} if hasattr(F, 'bars') else dict(PSG=.244, CITY=.186, ACM=.171, ASR=.533, ATM=.686, JUV=.192, SANTOS=.269, ALPINE=.206)
C = {s: F.CAP[s] * last[s] for s in last}
print('today, $ a trade', {s: round(v) for s, v in C.items()})
for eq in (5000, 25000):
    H = held * eq
    k = np.minimum(1, np.minimum(E.s.map(C).fillna(0).values, .02 * E.v24.values) / np.maximum(H.sum(1), 1e-9))
    H = H * k[:, None]
    dol = (H * np.c_[g[6], g[24]]).sum(1)
    print(f'${eq} fixed, today\'s caps for all: $ a year', {int(y): round(v) for y, v in pd.Series(dol).groupby(E.ko.dt.year).sum().items() if y >= 2024}, 'median trade $', round(np.median(H.sum(1)[t])), 'worst trade $', round(dol.min()))
# 4. taker sells in the last 10 minutes against the order
H = np.minimum(held.sum(1) * 5000, E.s.map(C).fillna(0).values)
q = (H / E.sellq.replace(0, np.nan))[t]
print('order / all market sells in the last 10 minutes, median by year', q.groupby(E.ko[t].dt.year).median().round(2).to_dict(), 'share above 1:', (q > 1).groupby(E.ko[t].dt.year).mean().round(2).to_dict())
for lim in (1.0, .5):
    H2 = held * 5000
    k = np.minimum(1, lim * E.sellq.fillna(0).values / np.maximum(H2.sum(1), 1e-9))
    dol = (H2 * k[:, None] * np.c_[g[6], g[24]]).sum(1)
    print(f'order at most {lim} x those sells: $ a year on $5,000', {int(y): round(v) for y, v in pd.Series(dol).groupby(E.ko.dt.year).sum().items() if y >= 2024})
# 5. perp funding paid by the shorts while held
for s, since in F.PERP.items():
    f = pd.read_parquet(os.path.join(ROOT, f'data/cache/binance_vision/funding/{s}USDT.parquet')).rate
    f.index = f.index.tz_localize(None).floor('min')
    k = np.flatnonzero(t & (E.s == s).values & (E.ko >= pd.Timestamp(since)).values)
    z = [f[(f.index > E.ko[i]) & (f.index <= E.ko[i] + pd.Timedelta('24h' if held[i, 1] else '6h'))].sum() for i in k]
    print(s, 'trades since the perp', len(k), 'funding earned a trade %', round(np.mean(z) * 100, 3) if z else None, 'worst', round(np.min(z) * 100, 2) if z else None)
# 6. luck: same weights on a random other match of the same club and year
rng = np.random.default_rng(1)
idx = np.flatnonzero(t)
R = []
for _ in range(500):
    j = np.array([rng.choice(np.flatnonzero(lab & (E.s == E.s[i]).values & (E.ko.dt.year == E.ko[i].year).values)) for i in idx]) if _ == 0 else j[rng.permutation(len(j))]
    R.append((held[idx] * np.c_[g[6][j], g[24][j]]).sum())
print('random matches: mean', round(np.mean(R) * 100, 1), '95th', round(np.quantile(R, .95) * 100, 1), 'real', round(pnl.sum() * 100, 1))
