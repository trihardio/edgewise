"""Books from the weekly scores: every version's daily returns to data/books_<mkt>.parquet, then the rolling choice (earlier years only), the equal-weight
list and random picks with the same persistence.   books.py <mkt> <min a20> <first rolling year> <tags, comma> [Ks] [luck draws]"""
from lib import *; from book import plans, market
mkt, amin, y0, tags = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), sys.argv[4].split(','); Ks = [int(k) for k in (sys.argv[5] if len(sys.argv) > 5 else '10,20,40').split(',')]; draws = int(sys.argv[6]) if len(sys.argv) > 6 else 0
P = Panel(mkt); mk = market(P, amin); f = D / f'books_{mkt}.parquet'; R = {}
S = {g: pd.read_parquet(D / f'score_{mkt}{"" if g == "-" else g}.parquet') for g in tags}; S = {g: s[s.a20 >= amin] for g, s in S.items()}
a = min(s.date.min() for s in S.values()); mk = mk[mk.index > a]; print('equal-weight list, no costs', stats(mk), years(mk), flush=True)
for g in tags:
    for K in Ks:
        for keep, ev in ((2, 1), (4, 1), (3, 4)):
            n = f'{g}_{K}_{keep}_{ev}'; R[n] = s = sim(P, plans(S[g], K, keep, ev), slots=K); print(n, stats(s), years(s), flush=True)
log(f'{mkt} score books {tags} amin {amin:.0f}', len(R)); X = pd.DataFrame(R); X.to_parquet(f)
for key in ('sharpe', 'ret'):
    s, pk = rolling(R, y0, key); print('ROLLING', key, stats(s), years(s), pk); m = mk[mk.index >= s.index[0]]; print('  list', stats(m), 'corr', round(s.corr(m), 2), '| same volatility as list', round(stats(m)['cagr'] * s.std() / m.std(), 1))
if draws:
    g = tags[0]; K, (keep, ev) = Ks[len(Ks) // 2], (4, 1); s0 = S[g]; z = s0.sort_values(['i', 'w']); pr = z.groupby('i').score.shift(1); rho = z.score.rank(pct=True).corr(pr.rank(pct=True)); print('weekly persistence of the score', round(rho, 2))
    rng = np.random.default_rng(0); out = []; ni, nw = int(s0.i.max()) + 1, int(s0.w.max()) + 1; w, i = s0.w.to_numpy(), s0.i.to_numpy()
    for d in range(draws):
        e = rng.standard_normal((nw, ni), 'float32')
        for t in range(1, nw): e[t] = rho * e[t - 1] + (1 - rho * rho) ** .5 * e[t]
        q = s0.assign(score=e[w, i]); r = sim(P, plans(q, K, keep, ev), slots=K); out.append(stats(r[r.index.year >= y0]))
    o = pd.DataFrame(out); print('random picks', draws, o.quantile([.05, .5, .95, 1]).round(2).to_dict('list'), flush=True)
