"""marcap yearly files -> panels, and a health check by year. build_kr.py 2005"""
import sys, glob; from lib import *
p = D / 'panel/kr'; p.mkdir(parents=True, exist_ok=True); fs = sorted(f for f in glob.glob(str(D / 'marcap/*.parquet')) if int(f[-12:-8]) >= int(sys.argv[1]))
import pyarrow.parquet as pq
print(pq.read_schema(fs[-1]).names)
rc = lambda f: next(c for c in pq.read_schema(f).names if c in ('ChagesRatio', 'ChangesRatio'))  # spelled both ways
cols = ['Code', 'Name', 'Market', 'Open', 'High', 'Low', 'Close', 'Changes', 'Amount', 'Marcap', 'Date', 'Stocks', 'Volume']
def rd(f, c):
    x = pd.read_parquet(f, columns=c); x['Date'] = pd.to_datetime(x['Date']); return x
idx, nm, sp = set(), {}, []
for f in fs:
    x = rd(f, ['Code', 'Name', 'Market', 'Date']); idx |= set(x.Date.unique()); z = x[x.Name.str.contains('스팩|기업인수목적', na=False)]; sp.append(z.groupby('Code').agg(name=('Name', 'last'), a=('Date', 'min'), b=('Date', 'max')).reset_index()); g = x[~x.Market.str.contains('KONEX')].sort_values('Date').groupby('Code')
    for c, n, m, a, b in zip(g.Name.last().index, g.Name.last(), g.Market.last(), g.Date.min(), g.Date.max()):
        nm[c] = (n, m, nm[c][2] if c in nm else a, b)
pd.concat(sp).groupby('Code').agg(name=('name', 'last'), a=('a', 'min'), b=('b', 'max')).reset_index().to_parquet(p / 'spac.parquet')
dates = pd.DatetimeIndex(sorted(idx)); codes = np.array(sorted(nm)); np.save(p / 'dates.npy', dates.to_numpy('datetime64[ns]')); np.save(p / 'codes.npy', codes)
pd.DataFrame([(c, *nm[c]) for c in codes], columns=['code', 'name', 'market', 'first', 'last']).to_parquet(p / 'names.parquet'); print(len(dates), len(codes))
W = {k: np.lib.format.open_memmap(p / f'{k}.npy', 'w+', 'float32', (len(dates), len(codes))) for k in 'O H L C R A M S'.split()}
for w in W.values(): w[:] = np.nan
Q = np.lib.format.open_memmap(p / 'Q.npy', 'w+', 'int8', (len(dates), len(codes)))  # 1 = KOSDAQ that day
for f in fs:
    x = rd(f, cols + [rc(f)]); x = x[~x.Market.str.contains('KONEX')]; i, j = dates.get_indexer(x.Date), np.searchsorted(codes, x.Code)
    for k, c in dict(O='Open', H='High', L='Low', C='Close', A='Amount', M='Marcap', S='Stocks').items(): W[k][i, j] = x[c].to_numpy('float32')
    base = (x.Close - x.Changes).to_numpy('float64'); W['R'][i, j] = np.where(base > 0, x.Close / base - 1, np.nan).astype('float32'); Q[i, j] = x.Market.str.contains('KOSDAQ').to_numpy('int8')
    r = np.where(base > 0, x.Close / base - 1, np.nan); q = x[rc(f)] / 100
    print(f[-12:-8], 'rows', len(x), 'days', x.Date.nunique(), 'names/day', round(len(x) / x.Date.nunique()), 'zero open', round((x.Open == 0).mean(), 4), 'zero vol', round((x.Volume == 0).mean(), 4),
          'flat', round((x.High == x.Low).mean(), 4), '|r|>31%', int((np.abs(r) > .31).sum()), 'r vs ratio off', int((np.abs(r - q) > .002).sum()), 'dups', int(x.duplicated(['Date', 'Code']).sum()), flush=True)
for w in W.values(): w.flush()
