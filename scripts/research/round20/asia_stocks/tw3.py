"""Do foreign and local-fund flows add to the Taiwan sales score? Main board, from June 2012. First each fact alone, by thirds of the years, then books.   tw3.py"""
from tw2 import *; import glob
b = B2('sii', 2012, 2026); ms, codes = b.ms, b.codes; av = pd.DataFrame(b.val).rolling(3, min_periods=1).mean().to_numpy(); px = b.close; Z = {k: np.full(b.val.shape, np.nan) for k in ('f_m', 't_m', 'f_w', 't_w')}
for t, m in enumerate(ms):
    f = D / f'tw/flow_{m}.parquet'
    if not f.exists(): continue
    x = pd.read_parquet(f); j = np.searchsorted(codes, x.code); j = np.where(j < len(codes), j, 0); q = codes[j] == x.code.to_numpy()
    for k in Z: Z[k][t, j[q]] = x[k].to_numpy(dtype=float)[q]
F = {k: v * px / av for k, v in Z.items()}; F['t_held'] = pd.DataFrame(np.where(np.isfinite(Z['t_m']), Z['t_m'] * px, np.nan)).rolling(3, min_periods=2).sum().to_numpy() / av; F['f_held'] = pd.DataFrame(np.where(np.isfinite(Z['f_m']), Z['f_m'] * px, np.nan)).rolling(3, min_periods=2).sum().to_numpy() / av
F |= {k: b.F[k] for k in ('sue', 'rec', 'acc1', 'yoy', 'ep', 'mom6', 'mom1', 'mom12', 'small')}; P = {k: ranks(v, b.uni) for k, v in F.items()}; ex = np.where(b.can & b.uni, b.ret, np.nan); ex = ex - np.nanmean(ex, 1)[:, None]; c3 = np.array_split(np.arange(6, len(ms) - 1), 3)
for k, p in P.items():
    ic = [pd.Series(p[t]).corr(pd.Series(ex[t]).rank()) for t in range(6, len(ms) - 1)]; print(f'{k:7s} rank corr {np.nanmean(ic):.3f} t {np.nanmean(ic) / np.nanstd(ic) * len(ic) ** .5:5.1f} top/bottom tenth % a month by third:', ' '.join(f'{100 * np.nanmean(ex[c][p[c] > .9]):5.2f}/{100 * np.nanmean(ex[c][p[c] <= .1]):5.2f}' for c in c3))
ok = np.isfinite(P['sue']); mean = lambda fs: np.where(ok, np.nanmean(np.stack([P[f] for f in fs]), 0), np.nan); base = ['sue', 'rec', 'acc1', 'yoy', 'ep', 'mom6']; R, n = {}, 0
V = {'mix': base, 'mix+fund': base + ['t_m'], 'mix+fund2': base + ['t_m', 't_held'], 'mix+foreign': base + ['f_m'], 'mix+both': base + ['t_m', 'f_m'], 'mix+week': base + ['t_w', 'f_w'], 'sales+fund': base[:4] + ['t_m'], 'mix+mom12': base + ['mom12'], 'sales+ep': base[:4] + ['ep'], 'sales+mom': base[:4] + ['mom6']}
for k, fs in V.items():
    for K, keep in ((10, 4), (20, 4), (40, 4)): n += 1; r = b.book(mean(fs), K, keep)['2012-09':]; R[f'{k}_{K}'] = r; print(f'{k}_{K}', st(r), '2x', st(b.book(mean(fs), K, keep, 2)['2012-09':])['cagr'], years(r), flush=True)
s, pk = rolling(R, 2015); print('ROLLING', st(s), years(s), pk); log('taiwan sales plus flows', n)
