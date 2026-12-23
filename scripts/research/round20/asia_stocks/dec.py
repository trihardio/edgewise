"""What does this market reward? Weekly quintiles of every fact, equal weight, before costs, against the whole list. dec.py <mkt> [min a20] [by] """
from lib import *
mkt = sys.argv[1]; amin = float(sys.argv[2]); X = pd.read_parquet(D / f'feat_{mkt}.parquet'); X = X[(X.a20 >= amin) & X.buy & (X.age > 60)]
X['fw1'] = X.fw1.clip(-.9, 3); h = sys.argv[3] if len(sys.argv) > 3 else 'fw1'; per = 50 if h == 'fw1' else 12.5
mean = X.groupby('w')[h].mean(); print('weeks', X.w.nunique(), 'names a week', round(len(X) / X.w.nunique()), 'average stock % a year', round(100 * per * mean.mean(), 1))
yr = X.groupby('w').date.first().dt.year; rows = []
for f in [c for c in X.columns if c not in ('w', 't', 'i', 'buy', 'fw1', 'fw4', 'date', 'gapn')]:
    g = X.groupby('w')[f].rank(pct=True); b = np.ceil(g * 10).clip(1, 10); m = X.groupby(['w', b])[h].mean().unstack().sub(mean, axis=0)
    q = 100 * per * m.mean(); half = yr.median(); t = lambda s: s.mean() / s.std() * len(s) ** .5 / (1 if h == 'fw1' else 2)
    if m.shape[1] < 8 or m[1].isna().all(): continue
    rows.append((f, *q.round(0).reindex(range(1, 11)).tolist(), round(t(m[1]), 1), round(t(m[10]), 1), *[np.round(100 * per * m.loc[yr[(yr <= half) == s].index, k].mean()) for k in (1, 10) for s in (True, False)]))
r = pd.DataFrame(rows, columns=['fact', *[f'd{k}' for k in range(1, 11)], 't1', 't10', 'd1a', 'd1b', 'd10a', 'd10b']); print(r.to_string(index=False))
