"""The Taiwan sales book over all years, judged. Chain: each January take the version (27 of them, three scores x three sizes x three keep bands) with the best Sharpe
on earlier months only and trade it for the year. Dead companies without sales get random scores (several draws). Then market filter, hedge, delay, bigger stocks, best months out.
tw4.py <sii|otc> <first data year> <first chain year> [draws]"""
from tw2 import *
board, y0, c0 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); draws = int(sys.argv[4]) if len(sys.argv) > 4 else 6; b = B2(board, y0, 2026); f = np.where(np.isfinite(b.S['sue']).sum(1) > 100)[0][0]; start = b.ser(np.zeros(len(b.ms))).index[f]
V = [(c, K, k) for c in ('sue', 'sales', 'mix') for K in (10, 20, 40) for k in (1, 2, 4)]; L = b.list_(None)[start:]
def all_(cx=1.0): return pd.DataFrame({f'{c}_{K}_{k}': b.book(b.S[c], K, k, cx) for c, K, k in V})[start:]
def line(n, s, extra=''): print(f'{n:34s}', st(s), extra, flush=True)
R = all_(); s, pk = rolling(R, c0); line('chain, sales of survivors', s, years(s)); print('   picks', pk); l = L[s.index[0]:]; line('   whole list same years', l, years(l)); R2 = all_(2.0); ch = lambda Q, pk: pd.concat([Q.loc[Q.index.year == y, v] for y, v in pk.items()]); line('   chain at 2x costs', ch(R2, pk))
out = []
for k in range(draws):
    b.build(np.random.default_rng(50 + k)); Q = all_(); q, p2 = rolling(Q, c0); out.append(q); line(f'chain, dead at random, draw {k}', q, f'{len(set(p2.values()))} versions used')
order = np.argsort([st(q)['cagr'] for q in out]); s = out[order[len(out) // 2]]; k = int(order[len(out) // 2]); line('MIDDLE DRAW', s, years(s)); b.build(np.random.default_rng(50 + k)); Q = all_(); _, pk = rolling(Q, c0); print('   picks', pk); s.rename('ret').to_frame().to_parquet(D / f'tw4_chain_{board}.parquet')
line('   2x costs', ch(all_(2.0), pk)); y = s.groupby(s.index.year).apply(lambda g: (1 + g).prod()); line('   without the best year', s[s.index.year != y.idxmax()], str(y.idxmax())); line('   without the 6 best months', s.drop(s.nlargest(6).index)); e = s - l; print('   months ahead of the list', f'{(e > 0).mean():.0%} of {len(e)}', 't of the monthly gap', round(e.mean() / e.std() * len(e) ** .5, 1), 'years ahead', f'{(y > l.groupby(l.index.year).apply(lambda g: (1 + g).prod())).sum()} of {len(y)}')
X = pd.read_parquet(D / 'idx_asia.parquet').taiwan.dropna(); i = X.index.searchsorted(s.index); i = np.minimum(i, len(X) - 1); m = pd.Series(np.append(X.to_numpy()[i[1:]] / X.to_numpy()[i[:-1]] - 1, 0), s.index); be = np.cov(s, m)[0, 1] / m.var(); line('   TAIEX price only', m); print('   beta to TAIEX %.2f, to the list %.2f, alpha to the list %.1f%% a year' % (be, np.cov(s, l)[0, 1] / l.var(), 1200 * (s.mean() - np.cov(s, l)[0, 1] / l.var() * l.mean())))
ma = X.rolling(200).mean(); on = pd.Series((X / ma).to_numpy()[np.maximum(i - 1, 0)] > 1, s.index); sw = on.ne(on.shift(1)).fillna(False); line('   only above the 200-day line', s.where(on, 0) - sw * .006, f'in the market {on.mean():.0%}')
line('   hedged, short TAIEX futures', s - m - .02 / 12); line('   hedged half', s - .5 * m - .01 / 12)
for c, K, kp in (('mix', 20, 4), ('sue', 40, 2)):
    S = b.S[c]; base = b.book(S, K, kp)[start:]; late = b.book(np.vstack([S[:1] * np.nan, S[:-1]]), K, kp)[start:]; line(f'{c}_{K}_{kp}', base[s.index[0]:]); line('   one month late', late[s.index[0]:])
    for a in (5e7, 2e8): b2 = np.where(b.val >= a, S, np.nan); r = b.book(b2, K, kp)[start:]; q = np.where(b.can & (b.val >= a) & np.isfinite(b.ret), b.ret, np.nan); line(f'   traded value from {a:.0e}', r[s.index[0]:], f'names {np.isfinite(b2[f:]).sum(1).mean():.0f}, their list {st(b.ser(np.nan_to_num(np.nanmean(q, 1)))[s.index[0]:])["cagr"]}')
r, turn, lg = b.book(b.S['mix'], 20, 4, detail=True); print('mix_20_4: new names a month', round(20 * turn[f:].mean(), 1), 'median traded value a day, TWD m', round(np.nanmedian([b.val[t, c] for t, c, _ in lg]) / 1e6), 'positions up', f'{np.mean([x > 0 for *_, x in lg]):.0%}', 'mean position month %.2f%%' % (100 * np.mean([x for *_, x in lg])), 'best 1% of position months give', f'{sum(sorted((x for *_, x in lg), reverse=True)[:len(lg) // 100]) / sum(x for *_, x in lg):.0%}')
log(f'taiwan chain checks {board}', 6)
