"""cafef.vn files -> data/panel/vn. Trading prices, volume and value come from the unadjusted file, returns from the adjusted one (dividends and rights in),
so no fact on a past day knows about a later split or dividend."""
from lib import *
p = D / 'panel/vn'; p.mkdir(parents=True, exist_ok=True)
def rd(sub, pre):
    fr = []
    for b in ('HSX', 'HNX', 'UPCOM'):
        x = pd.read_csv(next((D / 'vn' / sub).glob(f'{pre}{b}.*.csv')), encoding='utf-8-sig', dtype={'<Volume>': 'float64'}); x.columns = ['code', 'date', 'O', 'H', 'L', 'C', 'V']
        x = x[x.code.str.fullmatch('[A-Z][A-Z0-9]{2}', na=False)]; x['b'] = b; fr.append(x)
    x = pd.concat(fr).sort_values(['code', 'date', 'V']).drop_duplicates(['code', 'date'], keep='last'); x['date'] = pd.to_datetime(x.date.astype(str)); return x[x.date >= '2007-01-01']
x = rd('unadj', 'CafeF.RAW_'); z = rd('raw', 'CafeF.')
nd = x.groupby('date').code.size(); good = nd.index[nd > 0.3 * nd.rolling(21, center=True, min_periods=5).median()]; x = x[x.date.isin(good)]
dates = pd.DatetimeIndex(sorted(x.date.unique())); codes = np.array(sorted(x.code.unique())); np.save(p / 'dates.npy', dates.to_numpy('datetime64[ns]')); np.save(p / 'codes.npy', codes)
nm = x.sort_values('date').groupby('code').agg(market=('b', 'last'), first=('date', 'min'), last=('date', 'max')).reindex(codes).reset_index(); nm.insert(1, 'name', nm.code); nm.to_parquet(p / 'names.parquet')
def grid(x, k):
    i, j = dates.get_indexer(x.date), np.minimum(np.searchsorted(codes, x.code), len(codes) - 1); q = (i >= 0) & (codes[j] == x.code.to_numpy()); w = np.full((len(dates), len(codes)), np.nan, 'float32'); w[i[q], j[q]] = x[k].to_numpy('float32')[q]; return w
W = {k: grid(x, k) for k in 'OHLCV'}; C, O, V = W['C'], W['O'], W['V']; ac = grid(z, 'C'); bad = ~(C > 0)
for k in 'OHLC': W[k][bad] = np.nan
ac[~(ac > 0)] = np.nan; pr = pd.DataFrame(C).ffill(limit=60).shift(1).to_numpy(); pa = pd.DataFrame(ac).ffill(limit=60).shift(1).to_numpy(); Rr, Ra = C / pr - 1, ac / pa - 1
lim = .16; R = np.where(np.isfinite(Ra), Ra, Rr); same = np.abs(Ra - Rr) < .004 + .03 / np.maximum(ac, .05) * 0.35; R = np.where(same & np.isfinite(Rr), Rr, R)  # no event that day: the unadjusted return is the exact one
W['R'] = np.where(bad, np.nan, R).astype('float32'); W['A'] = ((W['H'] + W['L'] + C) / 3 * V * 1000).astype('float32')
for k in 'OHLCRA': np.save(p / f'{k}.npy', W[k])
y = dates.year; print('days', len(dates), 'names', len(codes), 'adjusted file misses', round(float((np.isnan(ac) & ~bad).sum() / (~bad).sum()), 4))
for Y in sorted(set(y)):
    q = y == Y; c = C[q]; r = W['R'][q]; print(Y, 'days', q.sum(), 'traded/day', int((c > 0).sum() / q.sum()), 'names in year', int((c > 0).any(0).sum()), 'zero open', round(float((~(O[q] > 0))[c > 0].mean()), 4), 'flat', round(float((W['H'][q] == W['L'][q])[c > 0].mean()), 3),
          '|r|>16%', int((np.abs(r) > .16).sum()), 'of them liquid', int(((np.abs(r) > .16) & (W['A'][q] > 1e9)).sum()), 'events', int((~same[q] & (c > 0) & np.isfinite(Rr[q]) & np.isfinite(Ra[q])).sum()), 'last seen', int((nm['last'].dt.year == Y).sum()), 'over 1bn', int((np.nan_to_num(W['A'][q]) >= 1e9).sum() / q.sum()))
