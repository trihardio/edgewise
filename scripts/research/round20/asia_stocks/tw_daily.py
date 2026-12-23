"""Daily marks of the yearly chain. Month returns stay the exchange's own; Yahoo closes only shape the path inside the month and are scaled to end on the month return.
tw_daily.py fetch <board> <first data year> <first chain year>   (Yahoo, one small request a name)      tw_daily.py mark <board> <first data year> <first chain year> <out name>
Writes returns_<name>.csv (the chain) and returns_<name>_200d.csv (the same, in cash while TAIEX closes under its 200-day line on the signal day)."""
from tw2 import *; import requests, time, json
what, board, y0, c0 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); YD = D / 'tw/yahoo'; YD.mkdir(exist_ok=True); b = B2(board, y0, 2026); T = len(b.ms); R, H = {}, {}
for c in ('sue', 'sales', 'mix'):
    for K in (10, 20, 40):
        for k in (1, 2, 4): r, _, lg = b.book(b.S[c], K, k, detail=True); v = f'{c}_{K}_{k}'; R[v] = r; h = [[] for _ in range(T)]; [h[t].append((j, x)) for t, j, x in lg]; H[v] = h
f = np.where(np.isfinite(b.S['sue']).sum(1) > 100)[0][0]; start = R['sue_10_1'].index[f]; mth, pk = rolling(pd.DataFrame(R)[start:], c0); print('picks', pk)
if what == 'fetch':
    S = requests.Session(); S.headers['User-Agent'] = 'paper-research-reader'; names = sorted({b.codes[j] for t in range(T) if int(b.ms[t][:4]) >= c0 - 1 for v in {pk.get(int(b.ms[t][:4]), pk[c0]), pk.get(int(b.ms[t][:4]) + 1, pk[max(pk)])} for j, _ in H[v][t]}); todo = [n for n in names if not (YD / f'{n}.parquet').exists()]; print(len(names), 'names,', len(todo), 'to get', flush=True); miss = 0
    for n in todo:
        x = None
        for suf in (('.TW', '.TWO') if board == 'sii' else ('.TWO', '.TW')):
            for k in range(4):
                try: r = S.get(f'https://query1.finance.yahoo.com/v8/finance/chart/{n}{suf}', params=dict(period1=1072915200, period2=int(time.time()), interval='1d'), timeout=40); break
                except requests.RequestException: time.sleep(10)
            time.sleep(1.2)
            if r.status_code == 200 and (j := (r.json()['chart'].get('result') or [None])[0]) and j.get('timestamp'):
                q = j['indicators']; t = pd.to_datetime(np.array(j['timestamp']) + 28800, unit='s').normalize(); x = pd.DataFrame(dict(c=q['quote'][0]['close'], o=q['quote'][0]['open'], a=q['adjclose'][0]['adjclose']), t).dropna(); break
        if x is None or x.empty: miss += 1; x = pd.DataFrame(dict(c=[], o=[], a=[]), pd.DatetimeIndex([]))
        x.to_parquet(YD / f'{n}.parquet')
    print('done, nothing for', miss, flush=True); raise SystemExit
cal = pd.read_parquet(D / 'idx_asia.parquet').taiwan.dropna(); days = cal.index; on = (cal / cal.rolling(200).mean() > 1).to_numpy(); cache = {}; bad = [0, 0]
get_ = lambda n: cache.setdefault(n, pd.read_parquet(YD / f'{n}.parquet') if (YD / f'{n}.parquet').exists() else pd.DataFrame())
def month(v, t):
    a = pd.Timestamp(b.d2[t]); z = pd.Timestamp(b.d2[t + 1]) if t < T - 1 else days[-1] + pd.Timedelta(days=1); d = days[(days >= a) & (days < z)]; K = int(v.split('_')[1]); w = np.zeros(len(d)); hs = H[v][t]
    if not len(d): return None
    for j, rr in hs:
        x = get_(b.codes[j]); bad[1] += 1; p = np.ones(len(d)); ok = len(x) and a in x.index and x.c[a] > 0 and x.o[a] > 0
        if ok: p = (x.a.reindex(d).ffill() / (x.o[a] * x.a[a] / x.c[a])).to_numpy()
        else: bad[0] += 1
        if t < T - 1: p = p * np.exp(np.log(max(1 + np.nan_to_num(rr), .01) / max(p[-1], .01)) * np.linspace(1 / len(d), 1, len(d)))  # what is left (last night, dividend tax, data gaps) is spread over the month
        w += p
    e = (w + (K - len(hs))) / K; raw = np.nan_to_num([x for _, x in hs]).sum() / K if hs else 0; fee = raw - R[v].iloc[t] if t < T - 1 else .002
    q = np.append(e[0] - 1, e[1:] / e[:-1] - 1); q[0] = (1 + q[0]) * (1 + raw - fee) / (1 + raw) - 1; return pd.Series(q, d)
out, flt, prev = [], [], True
for t in range(T):
    y = pd.Timestamp(b.d2[t]).year
    if y not in pk: continue
    q = month(pk[y], t)
    if q is None: continue
    now = bool(on[max(0, days.searchsorted(pd.Timestamp(b.d2[t])) - 1)]); g = q.copy() if now else q * 0; g.iloc[0] -= .006 * (now != prev); prev = now; out.append(q); flt.append(g)
for nm, o in ((sys.argv[5], out), (sys.argv[5] + '_200d', flt)):
    s = pd.concat(o); s.index.name = 'date'; s.rename('ret').to_csv(B / f'returns_{nm}.csv'); print(nm, stats(s), years(s), '| December 2026 %.1f%%, worst day %.1f%%, worst month %.1f%%' % (100 * ((1 + s['2026-12-14':]).prod() - 1), 100 * s.min(), 100 * ((1 + s).resample('ME').prod() - 1).min()))
print('months', st(mth), 'positions without a Yahoo path', bad)
