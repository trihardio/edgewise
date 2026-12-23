"""Calendar effects on the group indices of idx.py: holidays, turn of the month, year end, weekday. In at the close or open, out at the close or open.
Mean per trade in %, before costs, with t and the share of years above the average day.   cal.py <mkt>"""
from lib import *
mkt = sys.argv[1]; X = pd.read_parquet(D / f'idx_{mkt}.parquet'); d = X.index; gap = np.append((d[1:] - d[:-1]).days, 1); T = len(d); wd = d.dayofweek.to_numpy()
pre = np.where((gap >= 4) & (np.arange(T) < T - 1))[0]; ym = d.year * 12 + d.month; le = np.where(np.append(np.diff(ym) != 0, False))[0]; ye = np.where(np.append(np.diff(d.year) != 0, False))[0]
print('long breaks', len(pre), 'months', len(le), 'years', len(ye)); n = 0
for g in ('vw', 'big', 'mid', 'small', *(('kospi', 'kosdaq') if 'kospi_r' in X else ())):
    lr = np.log1p(X[f'{g}_r'].to_numpy()); mu = lr.mean(); cs = np.concatenate([[0], np.cumsum(lr)])  # cs[k] = sum of the first k days
    def ev(name, days, a, b):
        """hold from the close of day e+a to the close of day e+b"""
        global n; n += 1; e = days[(days + a >= 0) & (days + b < T)]; x = cs[e + b + 1] - cs[e + a + 1]; ex = x - mu * (b - a); yr = pd.Series(ex, d[e].year); t = ex.mean() / ex.std() * len(ex) ** .5
        h = np.array_split(ex, 2); print(f'{g:7s} {name:12s} {a:+d}..{b:+d} n {len(e):4d} mean {100 * x.mean():6.2f} above drift {100 * ex.mean():6.2f} t {t:5.1f} win {100 * (x > 0).mean():3.0f} halves {100 * h[0].mean():5.2f} {100 * h[1].mean():5.2f}')
    for a, b in ((-3, 0), (-1, 0), (0, 1), (0, 5), (-2, 2)): ev('long break', pre, a, b)
    for a, b in ((-1, 3), (-4, 3), (3, 9), (9, 15)): ev('month turn', le, a, b)
    for a, b in ((-20, -6), (-10, -3), (-6, 0), (-3, 0), (-3, 5), (-3, 15), (0, 5), (0, 15), (5, 30)): ev('year end', ye, a, b)
log(f'{mkt} calendar scan', n)
