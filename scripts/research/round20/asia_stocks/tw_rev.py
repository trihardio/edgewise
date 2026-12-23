"""Taiwan monthly sales. Every listed company must publish last month's sales by the 10th. Signal: close of the first session on or after the 11th;
order: next session's open; held to the same session a month later. Main board (TWSE), dead companies in (each month's own list). -> data/tw_month.parquet"""
from lib import *; import glob
T = D / 'tw'; OTC = len(sys.argv) > 1 and sys.argv[1] == 'otc'; O_ = 'o' if OTC else ''; fp = sorted(glob.glob(str(T / f'{O_}pair_*.parquet')))  # tw_rev.py otc = the second board (TPEx)
def load():
    px = []
    for f in fp:
        x = pd.read_parquet(f); d = sorted(x.date.unique())
        if OTC: x['sign'] = np.where(x.chg < 0, '-', '+'); x['chg'] = x.chg.abs(); x['pe'] = np.nan
        if len(d) < 2: continue
        x = x[x.code.str.fullmatch(r'[1-9]\d{3}')]; a, b = x[x.date == d[0]].set_index('code'), x[x.date == d[1]].set_index('code')
        y = a[['name', 'close', 'val', 'pe', 'bid', 'ask', 'sign', 'chg']].join(b[['open', 'high', 'low', 'close', 'val', 'bid', 'ask', 'sign', 'chg']], rsuffix='2', how='outer'); y['m'] = f[-15:-8]; y['d1'], y['d2'] = d[0], d[1]; px.append(y.reset_index())
    px = pd.concat(px)
    rv = pd.concat([pd.read_parquet(f).assign(bd=f.split('_')[1]) for f in glob.glob(str(T / 'rev_*.parquet'))]); rv = rv.drop_duplicates(['code', 'period'], keep='last')
    R = rv.pivot(index='period', columns='code', values='rev').sort_index(); R = R.reindex([str(p) for p in pd.period_range(R.index[0], R.index[-1], freq='M')]); PY = rv.pivot(index='period', columns='code', values='rev_py').reindex(R.index)
    return px, R, PY, rv
def facts(R, PY):
    """sales facts by the month they describe; all known by the 10th of the next month"""
    q, q1 = R.rolling(3).sum(), PY.rolling(3).sum(); yoy = (R / PY - 1).where(PY > 0); y3 = (q / q1 - 1).where(q1 > 0); y12 = (R.rolling(12).sum() / PY.rolling(12).sum() - 1).where(PY.rolling(12).sum() > 0)
    F = dict(yoy=yoy, y3=y3, y12=y12, acc=y3 - y3.shift(3), acc1=yoy - y3.shift(1), acc12=y3 - y12, rec=R / R.shift(1).rolling(24, min_periods=12).max(), rec3=q / q.shift(1).rolling(24, min_periods=12).max(),
             sue=(yoy - yoy.shift(1).rolling(12, min_periods=8).mean()) / yoy.shift(1).rolling(12, min_periods=8).std(), nrec=(R >= R.rolling(24, min_periods=13).max()).rolling(6).sum(), stab=-yoy.rolling(12, min_periods=8).std())
    return F
if __name__ == '__main__':
    px, R, PY, rv = load(); F = facts(R, PY); print('months', px.m.nunique(), 'names a month', round(len(px) / px.m.nunique()), 'rows without a fill price', round(px.open.isna().mean(), 3))
    px['rm'] = (pd.PeriodIndex(px.m, freq='M') - 1).astype(str)
    for k, v in F.items(): s = v.stack().rename(k); s.index.names = ['rm', 'code']; px = px.merge(s.reset_index(), on=['rm', 'code'], how='left')
    ref = pd.concat([pd.read_parquet(f).assign(k='_div' in f) for f in glob.glob(str(T / f'{O_}x_*.parquet'))]); ref['f'] = ref.prev / ref.ref; ref = ref[(ref.ref > 0) & (ref.prev > 0)]
    px = px.sort_values(['code', 'm']); nx = px.groupby('code').shift(-1); ms = sorted(px.m.unique()); nxt = dict(zip(ms, ms[1:])); dd = px.drop_duplicates('m').set_index('m').d2
    adj = {}  # what a share became between two fill days
    for c, g in ref.groupby('code'): adj[c] = (g.date.to_numpy(), g.f.to_numpy(), np.where(g.k, (1 - 1 / g.f).clip(lower=0), 0))
    mult, dv = np.ones(len(px)), np.zeros(len(px)); end = px.m.map(nxt).map(dd).to_numpy()
    for n, (c, a, b) in enumerate(zip(px.code, px.d2, end)):
        if c in adj and b == b: d, f, v = adj[c]; q = (d > np.datetime64(a)) & (d <= np.datetime64(b)); mult[n], dv[n] = f[q].prod(), v[q].sum()
    o2 = np.where(nx.m == px.m.map(nxt), nx.open.fillna(nx.close2), np.nan); px['gone'] = (nx.m != px.m.map(nxt)) & px.m.map(nxt).notna()
    px['ret'] = o2 / px.open * mult - 1 - .21 * dv;  # 21% of every payout is withheld from a foreigner
    px.loc[px.gone & px.open.notna(), 'ret'] = -0.3  # left the board inside the month (merger, move or failure): a loss of 30% is charged, see report
    tk = tick('tw', px.open.fillna(1)); px['cost'] = 2 * COMM['tw'] + .003 + 2 * tk / px.open; px['a'] = px[['val', 'val2']].min(axis=1)
    base = (px.close + np.where(px.sign == '-', px.chg.fillna(0), -px.chg.fillna(0))); px['d1r'] = px.close / base - 1; g = px.groupby('code'); px['mom1'] = px.close / g.close.shift(1) - 1; px['mom6'] = px.close / g.close.shift(6) - 1; px['mom12'] = px.close / g.close.shift(12) - 1
    px['gap'] = px.open / (px.close2 + np.where(px.sign2 == '-', px.chg2.fillna(0), -px.chg2.fillna(0))) - 1  # at the open against the reference price
    px.to_parquet(D / f'tw_month{"_otc" if OTC else ""}.parquet'); print(px.groupby(px.m.str[:4]).agg(n=('ret', 'count'), mean=('ret', 'mean'), med=('ret', 'median'), gone=('gone', 'sum'), big=('ret', lambda s: (s.abs() > .8).sum()), rev=('yoy', 'count')).round(4).to_string())
