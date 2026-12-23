"""Yearly refitted scoring. Every fact is cut into ten bins inside each week, a ridge fit gives each bin its weight, and only weeks that ended before the
year starts are used. learn.py <mkt> <min a20> <first test year> [fw1|fw4]  ->  data/score_<mkt>.parquet (w t i score)"""
from lib import *
mkt, amin, y0 = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]); h = sys.argv[4] if len(sys.argv) > 4 else 'fw4'; tag = sys.argv[5] if len(sys.argv) > 5 else ''
X = pd.read_parquet(D / f'feat_{mkt}.parquet'); X = X[(X.a20 >= amin) & (X.age > 60)].reset_index(drop=True); K = 10
F = [c for c in X.columns if c not in ('w', 't', 'i', 'buy', 'fw1', 'fw4', 'date', 'gapn', 'q')]
G = X.groupby('w'); B = np.empty((len(X), len(F)), 'int16')
for k, f in enumerate(F): r = G[f].rank(pct=True).to_numpy(); B[:, k] = np.where(np.isfinite(r), np.minimum((np.nan_to_num(r) * K).astype(int), K - 1), -1)
y = np.where(X.buy, X[h].clip(-.6, 1.0), np.nan); y = y - pd.Series(y).groupby(X.w).transform('mean').to_numpy(); sd = pd.Series(y).groupby(X.w).transform('std').to_numpy(); y = np.clip(y / sd, -3, 3).astype('float32')
yr = X.date.dt.year.to_numpy(); w = X.w.to_numpy(); nf = len(F); sc = np.full(len(X), np.nan, 'float32'); W = {}
def gram(rows):  # normal equations of the one-hot design, a block at a time
    XtX, Xty = np.zeros((nf * K, nf * K)), np.zeros(nf * K)
    for a in range(0, len(rows), 100000):
        q = rows[a:a + 100000]; Z = np.zeros((len(q), nf * K), 'float32')
        for k in range(nf): b = B[q, k]; g = b >= 0; Z[np.where(g)[0], k * K + b[g]] = 1
        XtX += Z.T @ Z; Xty += Z.T @ y[q]
    return XtX, Xty
XX, Xy, done = np.zeros((nf * K, nf * K)), np.zeros(nf * K), np.zeros(len(X), bool); good = np.isfinite(y)
for Y in range(y0, yr.max() + 1):
    cut = w[yr == Y].min() - (5 if h == 'fw4' else 2); rows = np.where(good & ~done & (w <= cut))[0]; a, b = gram(rows); XX += a; Xy += b; done[rows] = True
    lam = 0.002 * done.sum() / K + 50; beta = np.linalg.solve(XX + lam * np.eye(nf * K), Xy); W[Y] = beta
    q = np.where(yr == Y)[0]; s = np.zeros(len(q))
    for k in range(nf): b = B[q, k]; s += np.where(b >= 0, beta[k * K + np.maximum(b, 0)], 0)
    sc[q] = s; ic = pd.DataFrame(dict(w=w[q], s=s, y=y[q])).groupby('w')[['s', 'y']].apply(lambda g: g.s.corr(g.y, method='spearman')); print(Y, 'train rows', done.sum(), 'rank corr', round(ic.mean(), 3), 't', round(ic.mean() / ic.std() * len(ic) ** .5, 1), flush=True)
b = W[max(W)].reshape(nf, K); o = np.argsort(-(b.max(1) - b.min(1)))
for k in o[:14]: print(f'{F[k]:8s}', np.round(100 * b[k]).astype(int).tolist())
O_ = X.loc[np.isfinite(sc), ['w', 't', 'i', 'a20', 'buy', 'fw1', 'fw4', 'date']].copy(); O_['score'] = sc[np.isfinite(sc)]; O_.to_parquet(D / f'score_{mkt}{tag}.parquet')
