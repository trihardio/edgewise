"""How much do dead companies matter? Same rule on every listed stock and on today's survivors only, from the weekly fact tables (next open to the open four weeks later).
Rules: the whole list, last year's worst tenth, last year's best tenth, the wildest tenth.   surv.py kr jp vn"""
from lib import *
for mkt in sys.argv[1:]:
    X = pd.read_parquet(D / f'feat_{mkt}.parquet', columns=['w', 'i', 'r250', 'vol60', 'fw4', 'date', 'buy', 'age']); X = X[X.buy & (X.age > 120) & X.fw4.notna()]; P = Panel(mkt); C = P.C; T = len(P.dates); alive = np.isfinite(np.array(C[-30:])).any(0)
    X['alive'] = alive[X.i.to_numpy()]; X = X[(X.w - X.w.min()) % 4 == 0]; X['fw4'] = X.fw4.clip(-1, 3); y = X.date.dt.year; print(f'== {mkt} {X.date.min().date()} to {X.date.max().date()}, names {X.i.nunique()}, dead since {1 - X.drop_duplicates("i").alive.mean():.0%}')
    def rule(Z, k):
        g = Z.groupby('w'); q = pd.Series(True, Z.index) if k == 'list' else g.r250.rank(pct=True) <= .1 if k == 'worst year' else g.r250.rank(pct=True) > .9 if k == 'best year' else g.vol60.rank(pct=True) > .9; m = Z[q].groupby('w').fw4.mean(); n = len(m) / 13; return 100 * ((1 + m).prod() ** (1 / n) - 1)
    for k in ('list', 'worst year', 'best year', 'wildest'): a, b = rule(X, k), rule(X[X.alive], k); print(f'  {k:11s} everyone {a:6.1f}% a year, survivors only {b:6.1f}%: flattered by {b - a:5.1f} points')
