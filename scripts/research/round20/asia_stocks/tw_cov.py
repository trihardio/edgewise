"""Do the sales pages (printed today) still carry the companies that died? Share of priced names with a sales figure for the month before, dead against alive."""
from lib import *
X = pd.read_parquet(D / 'tw_month.parquet', columns=['m', 'code', 'name', 'close', 'val', 'ret', 'gone', 'yoy', 'sue', 'open']); X = X[X.close.notna()]; last = X.groupby('code').m.max(); end = X.m.max()
X['dead'] = X.code.map(last) < end; X['y'] = X.m.str[:4]; X['has'] = X.yoy.notna(); X['lastyear'] = X.dead & ((pd.PeriodIndex(X.code.map(last), freq='M') - pd.PeriodIndex(X.m, freq='M')).map(lambda k: k.n) <= 12)
print(X.groupby('y').agg(n=('has', 'size'), names=('code', 'nunique')).assign(alive=X[~X.dead].groupby('y').has.mean(), dead=X[X.dead].groupby('y').has.mean(), last12=X[X.lastyear].groupby('y').has.mean(), dead_names=X[X.dead].groupby('y').code.nunique()).round(3).to_string())
g = X[X.gone]; print('gone rows', len(g), 'with sales', round(g.has.mean(), 2)); print(g.tail(12)[['m', 'code', 'name', 'close', 'has']].to_string())
