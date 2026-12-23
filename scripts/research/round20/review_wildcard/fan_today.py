"""Review, claim 1, last step: against the lab's series, by half year, and what the same rule earns at today's spreads and borrow caps. Saves the corrected returns."""
import os

import numpy as np
import pandas as pd

import fan_book as F

E, X = F.load()
P = F.ridge(E, X)
lab, true = F.allowed(E, F.SINCE), F.allowed(E, F.TRUE)
Y = (2024, 2025, 2026)
L = pd.read_csv(F.HERE + '/../wildcard/returns_kickoff_short.csv', index_col=0, parse_dates=True).iloc[:, 0]
print('lab csv', F.stats(L))
a = F.book(E, P, lab, Y, start='2024-01-19', cash=5000)[0]
b = F.book(E, P, true, Y, start='2024-01-19', cash=5000)[0]
j = pd.concat([L, a], axis=1).dropna()
print('my $5,000 book', F.stats(a), 'corr daily', round(j.corr().iloc[0, 1], 2), 'weekly', round(j.resample('W').sum().corr().iloc[0, 1], 2))
half = lambda r: {f'{y}H{h}': round(x.sum() * 100, 1) for (y, h), x in r.groupby([r.index.year, (r.index.month > 6) + 1])}
print('by half year: lab', half(L), 'mine', half(a), 'every coin that could be borrowed', half(b))
b.rename('ret').to_csv(F.HERE + '/returns_kickoff_short_corrected.csv', index_label='date')
print('corrected', F.stats(b))
# today's spreads (23 December 2026 book) and dollar caps in every year, tokens that can still be borrowed
SPR = dict(PSG=.0042, CITY=.0054, ACM=.0059, ASR=.0038, ATM=.0015, JUV=.0053, SANTOS=.0037, ALPINE=.0014)
USD = dict(PSG=1195, CITY=920, ACM=850, ASR=533, ATM=686, JUV=943, SANTOS=538, ALPINE=824)
Z = E.copy()
Z['tick'] = np.maximum(E.s.map(SPR).fillna(.004) * E.o, E.tick)
for c in ('sell', 'buy6', 'buy24', 'wide6', 'wide24'):
    Z[c] = np.nan                       # the bar estimate, which matches the prints to 0.03% on average, with the wider spread
r, held, g = F.book(Z, P, lab, Y, start='2024-01-19')
t = held.sum(1) > 0
print("today's spreads, no cap", F.stats(r), 'trades', t.sum())
cap = E.s.map(USD).fillna(0).values
for eq in (5000, 10000):
    H = held * eq
    H = H * np.minimum(1, cap / np.maximum(H.sum(1), 1e-9))[:, None]
    d = pd.Series((H * np.c_[g[6], g[24]]).sum(1)).groupby(E.ko.dt.year).sum()
    print(f"today's spreads and caps, ${eq}: $ a year", {y: round(d[y]) for y in Y}, 'as % of the account', {y: round(d[y] / eq * 100, 1) for y in Y})
