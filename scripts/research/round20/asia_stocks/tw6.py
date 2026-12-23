"""Do quarterly earnings facts add to the Taiwan sales score?  Q1 is due 15 May, Q2 14 Aug (insurers 31 Aug), Q3 14 Nov, the year 31 March, so the signals of 11 June, 11 September,
11 December and 11 April are the first that use them, and each figure stays in use until the next one.   tw6.py <sii|otc>"""
from tw2 import *; import glob
board = sys.argv[1]; b = B2(board, 2012, 2026); ms, codes = b.ms, b.codes; q = []
for f in glob.glob(str(D / 'tw/is_*.parquet')): y, k = map(int, f[-14:-8].split('q')); x = pd.read_parquet(f); x['y'], x['q'] = y, k; q.append(x)
q = pd.concat(q).drop_duplicates(['code', 'y', 'q']); t = q.y * 4 + q.q - 1; per = np.arange(t.min(), t.max() + 1)
def cube(c):
    a = pd.DataFrame(dict(t=t, code=q.code, v=pd.to_numeric(q[c], errors='coerce'))).pivot(index='t', columns='code', values='v').reindex(index=per, columns=codes); s = a.copy(); fst = (per % 4 == 0); s[~fst] = (a - a.shift(1))[~fst]; return s  # one quarter alone
E, SA, G, OP = (cube(c) for c in ('eps', 'sales', 'gross', 'op')); d4 = E - E.shift(4); esue = d4 / d4.shift(1).rolling(8, min_periods=4).std(); gm, om = G / SA.where(SA > 0), OP / SA.where(SA > 0); FQ = dict(esue=esue, de=d4, dgm=gm - gm.shift(4), dgm1=gm - gm.shift(1), dom=om - om.shift(4), e4=E.rolling(4).sum()); F = {}
known = [max((p for p in per if (int(m[:4]), int(m[5:])) >= ((p // 4 + (1 if p % 4 == 3 else 0)), {0: 6, 1: 9, 2: 12, 3: 4}[p % 4])), default=-1) for m in ms]
for k, v in FQ.items(): a = v.to_numpy(); F[k] = np.stack([a[p - per[0]] if p >= 0 else np.full(len(codes), np.nan) for p in known])
F['epq'] = F.pop('e4') / b.close; F['epq'] = np.where(np.isfinite(F['epq']), np.maximum(F['epq'], 0), np.nan); F['desc'] = F.pop('de') / b.close; F |= {k: b.F[k] for k in ('sue', 'rec', 'acc1', 'yoy', 'ep', 'mom6')}; P = {k: ranks(v, b.uni) for k, v in F.items()}
i0 = ms.index('2015-06'); ex = np.where(b.can & b.uni, b.ret, np.nan); ex = ex - np.nanmean(ex, 1)[:, None]; c3 = np.array_split(np.arange(i0, len(ms) - 1), 3); print(board, 'names with earnings facts a month', int(np.isfinite(P['esue'][i0:]).sum(1).mean()))
for k, p in P.items():
    ic = [pd.Series(p[t]).corr(pd.Series(ex[t]).rank()) for t in range(i0, len(ms) - 1)]; print(f'{k:6s} rank corr {np.nanmean(ic):.3f} t {np.nanmean(ic) / np.nanstd(ic) * len(ic) ** .5:5.1f} top/bottom tenth % a month by third:', ' '.join(f'{100 * np.nanmean(ex[c][p[c] > .9]):5.2f}/{100 * np.nanmean(ex[c][p[c] <= .1]):5.2f}' for c in c3))
ok = np.isfinite(P['sue']); mean = lambda fs: np.where(ok, np.nanmean(np.stack([P[f] for f in fs]), 0), np.nan); base = ['sue', 'rec', 'acc1', 'yoy', 'ep', 'mom6']; b4 = base[:4]
V = {'mix': base, 'mix epq': b4 + ['epq', 'mom6'], 'mix+esue': base + ['esue'], 'mix+margins': base + ['dgm', 'dom'], 'mix+all': b4 + ['epq', 'mom6', 'esue', 'dgm', 'dom'], 'earnings only': ['esue', 'dgm', 'dom', 'desc'], 'earnings+value+mom': ['esue', 'dgm', 'dom', 'epq', 'mom6']}; R, n = {}, 0
for k, fs in V.items():
    for K, kp in ((10, 4), (20, 4), (40, 4)): n += 1; S = mean(fs); r = b.book(S, K, kp)['2015-06':]; R[f'{k}_{K}'] = r; print(f'{k}_{K}', st(r), '2x', st(b.book(S, K, kp, 2)['2015-06':])['cagr'], years(r), flush=True)
s, pk = rolling(R, 2018); print('ROLLING', st(s), years(s), pk); s, pk = rolling({k: v for k, v in R.items() if k.startswith('mix_')}, 2018); print('ROLLING mix only', st(s), years(s)); log(f'taiwan earnings facts {board}', n); pd.DataFrame(R).to_parquet(D / f'tw6_{board}.parquet')
