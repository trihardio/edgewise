"""mujinzou months -> panels. Prices are raw: a jump past the exchange's daily price limit that sits on a simple ratio is a split, and is taken out of the return."""
import glob; from lib import *
p = D / 'panel/jp'; p.mkdir(parents=True, exist_ok=True); fs = sorted(glob.glob(str(D / 'jp/*.parquet'))); idx, nm = set(), {}
def rd(f):
    x = pd.read_parquet(f); x['mkt'] = x.mkt.astype(str); x['code'] = x.code.astype(str); return x
def stock(x): return x.mkt.str.contains('東証|マザーズ|ＪＱ|JQ|ジャスダック|JASDAQ|ＨＣ') & (x.mkt.str.strip() != '東証') & ~x.name.str.contains('ＥＴＦ|ETF|ＥＴＮ|投信|リート|ＲＥＩＴ|投資法人')
for f in fs:
    x = rd(f); 
    if f in fs[::12]: print(f[-15:-8], x[x.date == x.date.max()].mkt.value_counts().to_dict())
    x = x[stock(x)]; idx |= set(x.date.unique())
    for c, n, m, b in x.sort_values('date').groupby('code').agg(n=('name', 'last'), m=('mkt', 'last'), b=('date', 'max')).itertuples(): nm[c] = (n, m, b)
dates = pd.DatetimeIndex(sorted(idx)); codes = np.array(sorted(nm)); np.save(p / 'dates.npy', dates.to_numpy('datetime64[ns]')); np.save(p / 'codes.npy', codes)
pd.DataFrame([(c, *nm[c]) for c in codes], columns=['code', 'name', 'market', 'last']).to_parquet(p / 'names.parquet'); W = {k: np.full((len(dates), len(codes)), np.nan, 'float32') for k in 'OHLCV'}
for f in fs:
    x = rd(f); x = x[stock(x)].sort_values('volume').drop_duplicates(['date', 'code'], keep='last'); i, j = dates.get_indexer(x.date), np.searchsorted(codes, x.code)
    for k, c in dict(O='open', H='high', L='low', C='close', V='volume').items(): W[k][i, j] = x[c].to_numpy('float32')
C, O, V = W['C'], W['O'], W['V']; pc = pd.DataFrame(np.where(C > 0, C, np.nan)).ffill(limit=30).shift(1).to_numpy()
LIM = np.array([(100, 30), (200, 50), (500, 80), (700, 100), (1000, 150), (1500, 300), (2000, 400), (3000, 500), (5000, 700), (7000, 1000), (10000, 1500), (15000, 3000), (20000, 4000), (30000, 5000), (50000, 7000), (70000, 10000), (100000, 15000), (150000, 30000), (200000, 40000), (300000, 50000), (500000, 70000), (700000, 100000), (1e6, 150000), (1e12, 300000)])
lim = LIM[np.minimum(np.searchsorted(LIM[:, 0], np.nan_to_num(pc), side='right'), len(LIM) - 1), 1]
R = C / pc - 1; f = np.where(O > 0, O, C) / pc; out = (np.abs(np.where(O > 0, O, C) - pc) > lim * 1.02) | (np.abs(C - pc) > lim * 1.02); simple = np.array([1/100, 1/50, 1/30, 1/25, 1/20, 1/15, 1/10, 1/8, 1/7, 1/6, 1/5, 1/4, 1/3, .4, .5, 2/3, 1/1.3, 1/1.2, 2, 3, 4, 5, 10, 20, 25, 50, 100, 1000, 1/1000, 1/200, 1/500])
t, i = np.where(out & np.isfinite(f)); near = simple[np.abs(np.log(f[t, i])[:, None] - np.log(simple)[None]).argmin(1)]; hit = np.abs(np.log(f[t, i] / near)) < .20
R[t[hit], i[hit]] = C[t[hit], i[hit]] / (pc[t[hit], i[hit]] * near[hit]) - 1; R[t[~hit], i[~hit]] = np.where(np.abs(f[t[~hit], i[~hit]] - 1) > .9, np.nan, R[t[~hit], i[~hit]])
W['R'] = R.astype('float32'); W['A'] = (V * np.where(np.isfinite(O) & (O > 0), (W['H'] + W['L'] + C) / 3, C)).astype('float32')
for k in 'OHLCRA': np.save(p / f'{k}.npy', W[k])
y = dates.year; print(len(dates), len(codes), 'past the limit', len(t), 'read as splits', int(hit.sum()))
for Y in sorted(set(y)): q = y == Y; c = C[q]; print(Y, 'days', q.sum(), 'names/day', int((c > 0).sum() / q.sum()), 'zero open', round(float(((O[q] <= 0) | ~np.isfinite(O[q]))[c > 0].mean()), 4), 'zero vol', round(float((V[q][c > 0] == 0).mean()), 4), '|r|>40%', int((np.abs(R[q]) > .4).sum()), 'splits', int(hit[y[t] == Y].sum()), 'gone during year', int(sum(nm[k][2].year == Y for k in codes)))
