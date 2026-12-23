"""Review, claim 3: joined event list, luck (same coin, 5 to 25 days away), years, notice after the start."""
import numpy as np
import pandas as pd

from fade import *
import prize_book as Z
from union import finish, lab_events

Y = range(2023, 2027)
a = pd.read_parquet(HERE + '/data/prize_facts.parquet')[['sym', 'pv', 'h', 't', 'ven', 'kind']]
b = lab_events('data/camp_ev.parquet')
b['kind'] = b.w
b = b[['sym', 'pv', 'h', 't', 'ven', 'kind']]


def book(E, **kw):
    E = E.copy()
    for k in ('start', 'end', 'both'):
        E['k_' + k] = Z.dedupe(E, np.ones(len(E), bool) if k == 'both' else (E.kind == k).values)
    R, _ = run(E, Z.ST, Z.w_of, **kw)
    return roll(R, Y)[0], R, E


def show(nm, E):
    r, R, E = book(E)
    q = E[E.k_both & (E.age < 180)]
    v = each(q, 96, 'be')
    y = q.t.dt.year.values
    print(nm, len(E), 'young', tstat(v, q.t.dt.normalize().values), {int(k): round(np.nanmean(v[y == k]) * 100, 1) for k in np.unique(y)})
    print('   ROLLING', stats(r), '| without 2025', stats(r[r.index.year != 2025]))
    return r, R, E


L = finish(b)
show("lab's events", L)
U = finish(pd.concat([a, b]).sort_values('h', kind='stable').drop_duplicates(['sym', 'h', 'kind']))
r, R, U = show('joined', U)
r.rename('ret').to_csv(HERE + '/returns_prize_fade_corrected.csv', index_label='date')
print('all 162', stats(R.loc['2023':].mean(axis=1)))
print('2x costs', stats(book(U, cx=2)[0]))
s = r.sort_values()
print('sum', round(r.sum() * 100), 'best 10 days', round(s[-10:].sum() * 100), 'worst 10', round(s[:10].sum() * 100), 'last 12 months', stats(r['2025-12-22':]))
m = (r['2025'].resample('ME').sum() * 100).round(0).astype(int).tolist()
print('2025 by month', m)
rng, tot, mid = np.random.default_rng(3), [], []
for _ in range(20):
    q = U.copy()
    q['h'] = q.h + rng.choice([-1, 1], len(q)) * rng.integers(120, 600, len(q))
    q = q[(q.h > 400) & (q.h < px.NH - 170)]
    q = q[[np.isfinite(px.perp(s_, v)[0][[h, h - 72]]).all() for s_, v, h in zip(q.sym, q.pv, q.h)]]
    q['t'] = px.IX[q.h.values]
    q = finish(q[['sym', 'pv', 'h', 't', 'ven', 'kind']].sort_values('h'))
    x, _, q = book(q)
    tot.append((1 + x).prod() - 1)
    mid.append(np.nanmean(each(q[q.k_both & (q.age < 180)], 96, 'be')))
real = (1 + r).prod() - 1
print('luck total: mean', round(np.mean(tot) * 100), '95th', round(np.quantile(tot, .95) * 100), 'share above real', np.mean(np.array(tot) >= real), 'real', round(real * 100), '| young net a trade at other hours', round(np.mean(mid) * 100, 2))
