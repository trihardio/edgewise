"""Quiet stock, first year high in 60 days: buy the next open, hold a fixed number of sessions. As a book with slots, on Korea (where the event was found) and Japan (where it was not).
Quiet = 60-day swings in the lowest part of the liquid list that day.   quiet.py <mkt> <min traded value> <first year> <first chain year>"""
from lib import *
mkt, amin, y0, c0 = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); P = Panel(mkt, y0 - 2); T, N = len(P.dates), P.n; lo = P.dates.searchsorted(pd.Timestamp(f'{y0}-01-01')); V, HI, OK, AGE = (np.zeros((T, N), 'float32') for _ in range(4)); A20 = np.zeros((T, N), 'float32')
for a in range(0, N, 300):  # blocks of stocks: 8 GB of memory
    z = slice(a, min(N, a + 300)); C, R, A, O = (np.array(getattr(P, k)[:, z], dtype='float32') for k in 'CRAO'); L = np.isfinite(C); r = np.where(np.isfinite(R) & L, R, 0); PA = np.exp(np.cumsum(np.log1p(np.clip(r, -.99, None)), 0)); D_ = lambda x: pd.DataFrame(x)
    V[:, z] = D_(np.where(L, r, np.nan)).rolling(60, min_periods=30).std(); h = PA >= D_(np.where(L, PA, np.nan)).rolling(250, min_periods=120).max().to_numpy() * .9999; was = D_(np.vstack([np.zeros((1, h.shape[1])), h[:-1]])).rolling(60, min_periods=1).max().to_numpy() > 0
    HI[:, z] = h & ~was; OK[:, z] = (O > 0) & (A > 0); AGE[:, z] = np.cumsum(L, 0); A20[:, z] = D_(np.where(L, A, np.nan)).rolling(20, min_periods=5).median()
liq = (A20 >= amin) & (AGE > 60) & (OK > 0); base = (HI > 0) & liq & (AGE > 250); W = np.where(liq, V, np.nan); R_, n = {}, 0
rk = pd.DataFrame(W).rank(axis=1, pct=True).to_numpy('float32'); print(mkt, 'events a year', {q: round((base & (rk <= q))[lo:].sum() / ((T - lo) / 245)) for q in (.2, .3, .5, 1.)}, flush=True)
def plan(m): return {t: np.where(m[t])[0][np.argsort(rk[t, np.where(m[t])[0]])] for t in range(lo, T - 1) if m[t].any()}
for q in (.2, .3, .5, 1.):
    pl = plan(base & (rk <= q))
    for h in (20, 60, 120):
        for K in (20, 40): n += 1; s, tr = sim(P, pl, hold=h, slots=K, detail=True); s = s[f'{y0}':]; R_[f'{q}_{h}_{K}'] = s; print(f'quiet {q} hold {h} slots {K}', stats(s), 'trades', len(tr), 'win', round(100 * (tr.ret > 0).mean()), 'avg %', round(100 * tr.ret.mean(), 2), years(s), flush=True)
s, pk = rolling(R_, c0); print('CHAIN', stats(s), years(s), pk); k = pk[max(pk)].split('_'); print('  last pick at 2x costs', stats(sim(P, plan(base & (rk <= float(k[0]))), hold=int(k[1]), slots=int(k[2]), cost_x=2)[f'{c0}':]), 'at 1x', stats(R_['_'.join(k)][f'{c0}':])); s.index.name = 'date'; s.rename('ret').to_csv(D / f'returns_quiet_{mkt}.csv')
rng = np.random.default_rng(0); q = .3; m = base & (rk <= q); cnt = m.sum(1); out = []
for _ in range(20):  # same days and number of buys, other quiet stocks
    pl = {t: rng.permutation(np.where(liq[t] & (rk[t] <= q))[0])[:cnt[t]] for t in range(lo, T - 1) if cnt[t]}; out.append(stats(sim(P, pl, hold=60, slots=40)[f'{c0}':])['cagr'])
print('random quiet stocks bought on the same days, hold 60, 40 slots: 5/50/95/max', np.round(np.quantile(out, [.05, .5, .95, 1]), 1), 'own', stats(R_['0.3_60_40'][f'{c0}':])); log(f'{mkt} quiet year high book', n)
