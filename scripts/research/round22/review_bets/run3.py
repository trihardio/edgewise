"""The bets again with an order that arrives minutes later, and with only the size that others really traded."""
import json
from pathlib import Path
import numpy as np, pandas as pd
from book import daily, stats
from rebuild import f
from run1 import chain
H = Path(__file__).resolve().parent; D = H / 'data'; LAB = H.parent / 'bets' / 'data'
mins = json.loads((D / 'minutes.json').read_text(encoding='utf-8')); fee = lambda c: .07 * c * (1 - c)
short = lambda d: {k: (float(v) if not isinstance(v, str) else v) for k, v in d.items() if k in ('total', 'pace', 'sharpe', 'dd', 'dd_of_start', 'active', 'green_all', 'green_act', 'weeks', 'months', 'worst', 'by')}


def later(b, mn):
    """The quote mn minutes after the signal, carried forward from the hour's quote."""
    out = []
    for r in b.itertuples():
        bid, ask = r.bid, r.ask
        for x in mins.get(f'{r.t}|{int(r.T)}') or []:
            if x['end_period_ts'] <= r.T + 60 * mn:
                k = '_dollars' if 'close_dollars' in x['yes_ask'] else ''; bid, ask = f(x['yes_bid']['close' + k]), f(x['yes_ask']['close' + k])
        out.append(ask if r.yesbet else 1 - bid)
    return np.array(out)


def show(nm, u, days, start):
    d = u.groupby(days).sum(); d.index = pd.to_datetime(d.index, unit='s'); print(f'   {nm:44s} ${u.sum():+.0f}', short(stats(d, start, '2026-12-23')), 'day t', round(d.sum() / np.sqrt((d ** 2).sum()), 1)); return d


tr = pd.concat([pd.read_parquet(LAB / x)[['t', 'time', 'price', 'n', 'side']] for x in ('truev_old_trades.parquet', 'trades_KXTRUEV.parquet')])
tr['ts'] = (pd.to_datetime(tr.time) - pd.Timestamp(0)) / pd.Timedelta(seconds=1); G = {t: x for t, x in tr.groupby('t')}
for nm, start, edges in (('frozen', '2026-04-17', None), ('rolling', '2026-06-01', None)):
    b = pd.read_parquet(D / f'bets_{nm}.parquet').reset_index(drop=True); prob = np.where(b.yesbet, b.p, 1 - b.p); print(nm, len(b), 'bets; minutes found for', sum(mins.get(f'{r.t}|{int(r.T)}') is not None for r in b.itertuples()))
    show('at the hour, 25 contracts', 25 * b.pnl, b.d0, start)
    for mn in (1, 2, 5, 15, 30):
        c = later(b, mn); ok = (c > 0) & (c < 1); same = ok & (c <= b.c + 1e-9); lim = ok & (c <= b.c + .02 + 1e-9)
        pnl = np.where(ok, b.win - c - fee(c), 0); print(f'   {mn} min later: price the same or better in {same.mean():.0%}, middle change {100 * np.median((c - b.c)[ok]):+.1f}c, mean {100 * np.mean((c - b.c)[ok]):+.1f}c; bets left with a 2c limit {lim.mean():.0%}: {100 * pnl[lim].mean():+.1f}c, the ones that ran away {100 * (b.pnl[~lim]).mean():+.1f}c at the old price')
        d = show(f'{mn} min later, limit 2c above the signal', pd.Series(np.where(lim, 25 * pnl, 0)), b.d0, start)
        if mn == 5: (d / 1000).reindex(pd.bdate_range(start, '2026-12-23'), fill_value=0).rename_axis('date').rename('ret').to_csv(H / f'returns_truev_{nm}_5min_review.csv')
    v = np.zeros(len(b))
    for i, r in enumerate(b.itertuples()):
        x = G.get(r.t)
        if x is None: continue
        x = x[(x.ts > r.T) & (x.ts <= r.T + 7200) & (x.side == ('yes' if r.yesbet else 'no'))]; v[i] = min(25, np.floor(x.n[(x.price if r.yesbet else 1 - x.price) <= r.c + 1e-9].sum()))
    d = show('only what others took within 2 hours', pd.Series(v * b.pnl), b.d0, start); (d / 1000).reindex(pd.bdate_range(start, '2026-12-23'), fill_value=0).rename_axis('date').rename('ret').to_csv(H / f'returns_truev_{nm}_taken_review.csv')
    show('5 contracts at most', 5 * b.pnl, b.d0, start)
    st = (b.c * 25).groupby(b.d0).sum(); print('   dollars staked a day with bets: middle', round(st.median()), 'most', round(st.max()), '| two days together, most', round(st.rolling(2).sum().max()))
print('Size of one order on our side at hours 1 to 4 UTC: clusters of trades in one second'); tr['hr'] = pd.to_datetime(tr.time).dt.hour; x = tr[tr.hr.between(1, 4) & tr.price.between(.05, .95)]
z = x.assign(sec=x.ts.round(), mon=pd.to_datetime(x.time).dt.month).groupby(['t', 'sec', 'price', 'mon'], as_index=False).n.sum(); print(z.groupby('mon').n.describe(percentiles=[.5, .9]).round(0)[['count', '50%', '90%', 'max']].to_string()); print('share of clusters with 25 or more', round((z.n >= 25).mean(), 2))
