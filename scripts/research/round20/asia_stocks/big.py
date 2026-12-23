"""Big companies only (top N by market value, or by money traded where market value is missing): which facts pay over the next four weeks, by period.   big.py <mkt> <N>"""
from lib import *
mkt, N = sys.argv[1], int(sys.argv[2]); import pyarrow.parquet as pq
cols = [c for c in pq.read_schema(D / f'feat_{mkt}.parquet').names if c not in ('q', 'gapn')]; X = pd.read_parquet(D / f'feat_{mkt}.parquet', columns=cols); size = 'cap' if 'cap' in X else 'a20'
X = X[X.groupby('w')[size].rank(ascending=False) <= N]; X = X[X.age > 250].copy(); X['y'] = X.date.dt.year; X['ex'] = X.fw4 - X.groupby('w').fw4.transform('mean'); X['mom_vol'] = X.m12 / X.vol60; X['calm'] = -X.vol60; cuts = np.quantile(X.y, [0, .34, .67, 1]).astype(int)
F = [c for c in X if c not in ('w', 't', 'i', 'buy', 'fw1', 'fw4', 'date', 'y', 'ex')]; G = X.groupby('w'); print(mkt, 'top', N, 'by', size, 'rows', len(X), 'mean 4 weeks %.2f%%' % (100 * X.fw4.mean()), 'periods', cuts); out = []
for f in F:
    r = G[f].rank(pct=True); c = pd.DataFrame(dict(w=X.w, r=r, e=X.ex)).dropna(); ic = c.groupby('w')[['r', 'e']].apply(lambda q: q.r.corr(q.e)); d = [(f'{100 * X.ex[(r > .9) & (X.y > a) & (X.y <= b)].mean():5.2f}/{100 * X.ex[(r <= .1) & (X.y > a) & (X.y <= b)].mean():5.2f}') for a, b in zip(cuts[:-1], cuts[1:])]
    out.append((abs(ic.mean() / ic.std() * (len(ic) / 4) ** .5), f'{f:8s} rank corr {ic.mean():6.3f} t {ic.mean() / ic.std() * (len(ic) / 4) ** .5:5.1f}  top/bottom tenth, 4 weeks above the group: ' + '  '.join(d)))
for _, l in sorted(out, reverse=True)[:22]: print(l)
log(f'{mkt} fact scan top {N}', len(F))
