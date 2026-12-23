"""Review, claim 2: compare my event list and book with the lab's, then luck (same coins, other hours) and what a standing short of the same coins earns."""
import numpy as np
import pandas as pd

from fade import *

W = HERE + '/../wildcard/'
Y = range(2022, 2027)
lab = pd.read_csv(W + 'returns_upgrade_fade.csv', index_col=0, parse_dates=True).iloc[:, 0]
mine = pd.read_csv(HERE + '/data/up_mine.csv', index_col=0, parse_dates=True).ret
print('lab csv', stats(lab))
j = pd.concat([lab, mine], axis=1).dropna()
print('daily corr', round(j.corr().iloc[0, 1], 2), 'weekly', round(j.resample('W').sum().corr().iloc[0, 1], 2))
E = pd.read_parquet(HERE + '/data/up_facts.parquet')
L = pd.read_parquet(W + 'data/up_all.parquet')
L['sym'] = px.C.symbol.values[L.i.values]
L['pv'] = px.C.exchange.values[L.i.values]
L['t'] = px.IX[L.h.values]
near = lambda A, B, k: np.array([bool(((B.sym == s) & ((B.h - h).abs() <= k)).any()) for s, h in zip(A.sym, A.h)])
a, b = near(E, L, 0), near(L, E, 0)
print('mine', len(E), 'same hour in lab', a.sum(), 'within 48 h', near(E, L, 48).sum(), '| lab', len(L), 'same hour in mine', b.sum(), 'within 48 h', near(L, E, 48).sum())
d = lambda e: tstat(each(e, 96, 'be'), e.t.dt.normalize().values) if len(e) > 5 else ''
L['slip'] = [SLIP.get((v, s), .001) for v, s in zip(L.pv, L.sym)]
L['age'] = 999
o72 = [px.perp(s, v)[0][max(0, h - 336):h + 1] for s, v, h in zip(L.sym, L.pv, L.h)]
L['vol'] = [np.nanstd(np.diff(np.log(x))) * 24**.5 for x in o72]
L['run'] = L.ru72
onlyE, onlyL = E[~near(E, L, 48)], L[~near(L, E, 48)].reset_index(drop=True)
print('both, my hour', d(E[near(E, L, 48)]))
print('both, lab hour', d(L[near(L, E, 48)]))
print('only mine', d(onlyE), onlyE.sym.value_counts().head(8).to_dict())
print('only lab', d(onlyL), onlyL.sym.value_counts().head(8).to_dict(), onlyL.ven.value_counts().to_dict())
R, _ = run(L, UP, up_w)
r, _ = roll(R, Y)
print("lab's events in my engine", stats(r))
# luck: every event moved 10 to 60 days, same coin
rng = np.random.default_rng(5)
real, tot, mid = (1 + mine).prod() - 1, [], []
for _ in range(25):
    q = E.copy()
    q['h'] = q.h + rng.choice([-1, 1], len(q)) * rng.integers(240, 1440, len(q))
    q = q[(q.h > 400) & (q.h < px.NH - 170)]
    ok = [np.isfinite(px.perp(s, v)[0][[h, h - 72]]).all() for s, v, h in zip(q.sym, q.pv, q.h)]
    q = q[ok]
    avg = np.cumsum(px.average())
    q['run'] = [px.perp(s, v)[0][h] / px.perp(s, v)[0][h - 72] - 1 - avg[h - 1] + avg[h - 73] for s, v, h in zip(q.sym, q.pv, q.h)]
    q = q.sort_values('h').reset_index(drop=True)
    q['t'] = px.IX[q.h.values]
    mid.append(np.nanmean(each(q, 96, 'be')))
    tot.append((1 + roll(run(q, UP, up_w)[0], Y)[0]).prod() - 1)
print('luck: mean total', round(np.mean(tot) * 100), '95th', round(np.quantile(tot, .95) * 100), 'share above real', np.mean(np.array(tot) >= real), 'real', round(real * 100), '| net a trade at other hours', round(np.mean(mid) * 100, 2))
