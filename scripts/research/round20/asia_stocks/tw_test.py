"""Taiwan sales facts: monthly rank correlation, top and bottom tenth, by year; then rolling books. tw_test.py [min traded value, NT$]"""
from lib import *
amin = float(sys.argv[1]) if len(sys.argv) > 1 else 1e7; X = pd.read_parquet(D / 'tw_month.parquet'); X['y'] = X.m.str[:4].astype(int); X['small'] = -np.log(X.val.clip(lower=1)); X['ep'] = np.where(X.pe > 0, 1 / X.pe, 0); X['lowpx'] = -X.close
X = X[(X.a >= amin) & (X.open > 0) & X.ret.notna() & (X.gap < .098)]; g = X.groupby('m'); X['ex'] = X.ret - g.ret.transform('mean'); print('rows', len(X), 'names a month', round(len(X) / X.m.nunique()), 'months', X.m.nunique(), 'mean month %', round(100 * g.ret.mean().mean(), 2), 'cost %', round(100 * X.cost.median(), 2))
FS = ['yoy', 'y3', 'y12', 'acc', 'acc1', 'acc12', 'rec', 'rec3', 'sue', 'nrec', 'stab', 'mom1', 'mom6', 'mom12', 'small', 'ep', 'd1r', 'lowpx']
for f in FS:
    r = g[f].rank(pct=True); ic = pd.DataFrame(dict(m=X.m, r=r, e=X.ex)).dropna().groupby('m')[['r', 'e']].apply(lambda q: q.r.corr(q.e, method='spearman')); t, b = X.ex[r > .9], X.ex[r <= .1]; ty = t.groupby(X.y).mean() * 100
    print(f'{f:6s} ic {ic.mean():.3f} t {ic.mean() / ic.std() * len(ic) ** .5:5.1f} top {100 * t.mean():5.2f} bottom {100 * b.mean():5.2f} | top by year', ' '.join(f'{v:.1f}' for v in ty), flush=True)
log('taiwan sales facts scan', len(FS))
