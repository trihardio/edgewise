"""Review rebuild, claim 2: the upgrade fade."""
import numpy as np
import pandas as pd

from fade import *

E = pd.read_parquet(HERE + '/data/up_ev.parquet')
E = E[(E.lead >= E.ven.map(dict(binance=2, bybit=1))) & (E.lead <= 45 * 24) & ~E.coin.isin(['BTC', 'ETH', 'USDT', 'USDC', 'BUSD'])]
E = E.sort_values(['t', 'ven'])          # Binance's notice wins a tie
E = facts(E)
E.to_parquet(HERE + '/data/up_facts.parquet')
day = E.t.dt.normalize().values
print('by venue and year', E.groupby(['ven', E.t.dt.year]).size().to_dict(), 'coins', E.sym.nunique())
print('perps the lab never loaded:', int((~E.sym.isin(px.C.symbol)).sum()), 'events of', sorted(set(E.sym) - set(px.C.symbol))[:12])
avg = np.cumsum(px.average())
for n in (24, 48, 96, 168):
    for hd in ('be', 'alt', 'no'):
        print(n, hd, 'net', tstat(each(E, n, hd), day))
for v in ('binance', 'bybit'):
    e = E[E.ven == v]
    print(v, '96 be', tstat(each(e, 96, 'be'), e.t.dt.normalize().values), '| 168', tstat(each(e, 168, 'be'), e.t.dt.normalize().values))
R, _ = run(E, UP, up_w)
R.to_parquet(HERE + '/data/up_R.parquet')
Y = range(2022, 2027)
r, pk = roll(R, Y)
print('ROLLING', stats(r))
print('picks', pk[2022][:3], pk[2024][:3], pk[2026][:3])
r.rename('ret').to_csv(HERE + '/data/up_mine.csv', index_label='date')
print('all 150', stats(R.loc['2022':].mean(axis=1)))
for n in (1, 10, 20):
    print('top', n, stats(roll(R, Y, n)[0]))
for nm, kw in [('2x costs', dict(cx=2)), ('1 h late', dict(lag=1)), ('6 h late', dict(lag=6))]:
    print(nm, stats(roll(run(E, UP, up_w, **kw)[0], Y)[0]))
b = E[E.ven == 'binance'].reset_index(drop=True)
print('Binance notices only', stats(roll(run(b, UP, up_w)[0], Y)[0]))
