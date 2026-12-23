"""Review, claims 2 and 3: both event lists joined (either parser misses real events the other has), my engine; prize luck check."""
import sys

import numpy as np
import pandas as pd

from fade import *
import prize_book as Z

W = HERE + '/../wildcard/'


def lab_events(p):
    L = pd.read_parquet(W + p)
    L['sym'], L['pv'] = px.C.symbol.values[L.i.values], px.C.exchange.values[L.i.values]
    return L.assign(t=px.IX[L.h.values])


def finish(L):
    """same facts for both lists, computed here"""
    avg = np.cumsum(px.average())
    r = []
    for s, v, h in zip(L.sym, L.pv, L.h):
        o, _, q = px.perp(s, v)
        w = o[max(0, h - 336):h + 1]
        r.append((np.nansum(q[max(0, h - 168):h]) / 7, o[h] / o[h - 72] - 1 - avg[h - 1] + avg[h - 73], np.nanstd(np.diff(np.log(w[np.isfinite(w)]))) * 24**.5, (h - np.flatnonzero(np.isfinite(o))[0]) / 24, SLIP.get((v, s), .001)))
    L = L.copy()
    L[['dv', 'run', 'vol', 'age', 'slip']] = r
    return L[(L.dv > 1e6) & np.isfinite(L.run)].reset_index(drop=True)


if __name__ == '__main__':
    # upgrades
    a = pd.read_parquet(HERE + '/data/up_facts.parquet')[['sym', 'pv', 'h', 't', 'ven']]
    b = lab_events('data/up_all.parquet')[['sym', 'pv', 'h', 't', 'ven']]
    b = b[~b.sym.isin(['BTCUSDT'])]
    U = finish(pd.concat([a, b]).sort_values('h', kind='stable'))
    U = U[Z.dedupe(U, np.ones(len(U), bool))].reset_index(drop=True)
    day = U.t.dt.normalize().values
    print('UPGRADES joined', len(U), 'days', U.t.dt.normalize().nunique())
    for n in (96, 168):
        print(n, tstat(each(U, n, 'be'), day), '| binance', tstat(each(U[U.ven == 'binance'], n, 'be'), day[(U.ven == 'binance').values]), '| bybit', tstat(each(U[U.ven == 'bybit'], n, 'be'), day[(U.ven == 'bybit').values]))
    Y = range(2022, 2027)
    R, _ = run(U, UP, up_w)
    r, pk = roll(R, Y)
    print('ROLLING joined', stats(r))
    r.rename('ret').to_csv(HERE + '/returns_upgrade_fade_corrected.csv', index_label='date')
    print('all 150', stats(R.loc['2022':].mean(axis=1)))
    print('without the best year', stats(r[r.index.year != max(range(2022, 2027), key=lambda y: r[r.index.year == y].sum())]))
    print('2x costs', stats(roll(run(U, UP, up_w, cx=2)[0], Y)[0]))
    print('1 h late', stats(roll(run(U, UP, up_w, lag=1)[0], Y)[0]))
    b10 = r.sort_values()
    print('best 10 days', round(b10[-10:].sum() * 100, 1), 'worst 10', round(b10[:10].sum() * 100, 1), 'sum', round(r.sum() * 100, 1), 'corr with BTC', round(np.corrcoef(r, pd.Series(BTC[0], index=px.IX).resample('D').first().pct_change().shift(-1).reindex(r.index).fillna(0))[0, 1], 2))
    # prizes
    E = pd.read_parquet(HERE + '/data/prize_facts.parquet')
    lab = pd.read_csv(W + 'returns_prize_fade.csv', index_col=0, parse_dates=True).iloc[:, 0]
    mine = pd.read_csv(HERE + '/data/prize_mine.csv', index_col=0, parse_dates=True).ret
    j = pd.concat([lab, mine], axis=1).dropna()
    print('PRIZES lab csv', stats(lab), '| corr with mine daily', round(j.corr().iloc[0, 1], 2), 'weekly', round(j.resample('W').sum().corr().iloc[0, 1], 2))
    c = pd.read_parquet(W + 'data/camp_ev.parquet')
    print(len(c), list(c.columns), sys.argv[1:])
