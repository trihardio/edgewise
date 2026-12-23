"""Calendar habits of the Asian indices (Yahoo, no dead-company problem): in at one close, out at another. 0.15% a round trip side cost for an ETF order.
Windows are fixed here, every market gets the same ones; the yearly chain picks among windows on earlier years only.   idxcal.py"""
from lib import *; import requests, time, json
IX = dict(japan='^N225', korea='^KS11', taiwan='^TWII', hongkong='^HSI', china='000001.SS', india='^BSESN', malaysia='^KLSE', thailand='^SET.BK', singapore='^STI', philippines='PSEI.PS', australia='^AXJO', indonesia='^JKSE'); S = requests.Session(); S.headers['User-Agent'] = 'paper-research-reader'
f = D / 'idx_asia.parquet'
if not f.exists():
    out = {}
    for k, s in IX.items():
        j = S.get(f'https://query1.finance.yahoo.com/v8/finance/chart/{s}', params=dict(period1=631152000, period2=int(time.time()), interval='1d'), timeout=60).json()['chart']['result'][0]; q = j['indicators']['quote'][0]
        t = pd.to_datetime(np.array(j['timestamp']) + j['meta']['gmtoffset'], unit='s').normalize(); x = pd.Series(q['close'], t, dtype=float); out[k] = x[~x.index.duplicated(keep='last')].dropna(); time.sleep(2)
    pd.DataFrame(out).to_parquet(f)
X = pd.read_parquet(f); X = X.loc[:, X.notna().sum() > 3000]; COSTS = .0015; n = 0; R = {}
for k in X:
    c = X[k].dropna(); r = c.pct_change().fillna(0); print(f'{k:11s} from {c.index[0].date()} days a year {len(c) / ((c.index[-1] - c.index[0]).days / 365.25):.0f} flat {100 * (r == 0).mean():.1f}% jumps>12% {(r.abs() > .12).sum()}')
def win(c, name):
    """bool per day: hold from the close before into this close"""
    d = c.index; T = len(d); h = np.zeros(T, bool); m = d.year * 12 + d.month; first = np.where(np.append(True, m[1:] != m[:-1]))[0]; gap = np.append(np.diff(d.values).astype('timedelta64[D]').astype(int), 1)
    def put(e, a, b):
        for z in e: h[max(0, z + a):max(0, min(T, z + b + 1))] = True
    if name == 'month turn': put(first, -1, 2)
    if name == 'month turn wide': put(first, -4, 2)
    if name == 'before holiday': put(np.where(gap >= 4)[0], -1, 0)
    if name == 'around holiday': put(np.where(gap >= 4)[0], -1, 2)
    if name == 'long break': put(np.where(gap >= 6)[0], -4, 0)
    if name == 'november to april': h = np.isin(d.month, (11, 12, 1, 2, 3, 4))
    if name == 'december 15 to january 15': h = ((d.month == 12) & (d.day >= 15)) | ((d.month == 1) & (d.day <= 15))
    if name == 'thursday friday': h = np.isin(d.dayofweek, (3, 4))
    if name == 'first half month': h = d.day <= 15
    return np.asarray(h)
W = ['month turn', 'month turn wide', 'before holiday', 'around holiday', 'long break', 'november to april', 'december 15 to january 15', 'thursday friday', 'first half month']
for w in W:
    z = {}; line = []
    for k in X:
        c = X[k].dropna()['2000':]; r = c.pct_change().fillna(0); h = win(c, w); sw = np.abs(np.diff(np.append(0, h.astype(int)))); s = r * h - sw * COSTS; z[k] = s; n += 1; ex = r[h].mean() - r[~h].mean(); se = (r[h].var() / h.sum() + r[~h].var() / (~h).sum()) ** .5; line.append(f'{k[:5]} {ex / se:.1f}')
    p = pd.DataFrame(z).fillna(0).mean(axis=1); R[w] = p; print(f'{w:26s}', stats(p), 'in the market', round(np.mean([win(X[k].dropna()["2000":], w).mean() for k in X]), 2), '| t against other days:', ' '.join(line))
b = pd.DataFrame({k: X[k].dropna()['2000':].pct_change() for k in X}).fillna(0).mean(axis=1); print('all twelve held', stats(b), years(b)); s, pk = rolling(R, 2006); print('ROLLING', stats(s), years(s), pk); log('asian index calendar', n)
