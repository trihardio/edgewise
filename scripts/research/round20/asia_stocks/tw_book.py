"""Taiwan sales books, monthly. A score from facts known at the signal close, refitted each January on earlier months only (ridge on ten bins a fact), top K held,
a name stays while it ranks inside keep x K. Only what changes hands pays costs. Rolling choice among versions; random picks; doubled costs.
tw_book.py [min traded value]"""
from lib import *
amin = float(sys.argv[1]) if len(sys.argv) > 1 else 1e7; X = pd.read_parquet(D / 'tw_month.parquet'); X['y'] = X.m.str[:4].astype(int); X['small'] = -np.log(X.val.clip(lower=1)); X['ep'] = np.where(X.pe > 0, 1 / X.pe, 0); X['lowpx'] = -X.close
X = X[(X.val >= amin) & X.close.notna()].copy(); X['can'] = (X.open > 0) & (X.gap < .098) & (X.a > 0); ms = sorted(X.m.unique()); X['n'] = X.m.map({m: i for i, m in enumerate(ms)}); g = X.groupby('m')
SALES = ['yoy', 'y3', 'acc', 'acc1', 'acc12', 'rec', 'rec3', 'sue', 'nrec', 'stab']; PRICE = ['mom1', 'mom6', 'mom12', 'small', 'ep', 'd1r', 'lowpx']; r = X.ret.clip(-.6, 1.5); X['ex'] = r - r.groupby(X.m).transform('mean'); X['z'] = (X.ex / X.ex.groupby(X.m).transform('std')).clip(-3, 3)
for f in SALES + PRICE: X['p_' + f] = g[f].rank(pct=True).astype('float32')
# fixed blends need no fitting
X['S_sue'] = X.p_sue; X['S_sales'] = X[['p_' + f for f in ('sue', 'rec', 'acc1', 'yoy')]].mean(axis=1).where(X.p_sue.notna()); X['S_mix'] = X[['p_' + f for f in ('sue', 'rec', 'acc1', 'yoy', 'ep', 'mom6')]].mean(axis=1).where(X.p_sue.notna())
def fit(fs, y0, K=10):
    B = np.stack([np.where(X['p_' + f].notna(), np.minimum((X['p_' + f].fillna(0) * K).astype(int), K - 1), -1) for f in fs], 1); Z = np.zeros((len(X), len(fs) * K), 'float32')
    for k in range(len(fs)): b = B[:, k]; q = b >= 0; Z[np.where(q)[0], k * K + b[q]] = 1
    s = np.full(len(X), np.nan); good = (X.can & X.z.notna()).to_numpy(); n, y = X.n.to_numpy(), X.y.to_numpy()
    for Y in range(y0, 2027):
        first = n[y == Y].min(); tr = good & (n <= first - 2); q = y == Y; A, v = Z[tr], X.z.to_numpy()[tr]; beta = np.linalg.solve(A.T @ A + (0.01 * tr.sum() / K + 50) * np.eye(A.shape[1]), A.T @ v); s[q] = Z[q] @ beta
    return s
def book(col, K, keep=2.0, cx=1.0, ycol=None, detail=False):
    held, out, tr = {}, [], []
    for m in ms:
        h = X[X.m == m]; h = h[h[col].notna()].sort_values(col, ascending=False); rk = dict(zip(h.code, range(len(h)))); H = h.set_index('code')
        stay = [c for c in held if rk.get(c, 10 ** 9) < keep * K]; new = [c for c in h.code[h.can] if c not in held][:K - len(stay)]
        full = LK[m]; cost = sum(held[c] * (COMM['tw'] + .003 + full.tk.get(c, .003)) * cx for c in held if c not in stay)  # sold at this open
        w = {c: 1 / K for c in stay + new}; cost += sum((COMM['tw'] + full.tk.get(c, .003)) * cx / K for c in new); cost += sum(abs(held[c] - 1 / K) * .002 * cx for c in stay)
        rr = {c: full.ret.get(c, np.nan) for c in w}; rr = {c: (0.0 if v != v else v) for c, v in rr.items()}; ret = sum(w[c] * rr[c] for c in w) - cost; out.append((m, ret, len(w), len(new))); tr += [(m, c, rr[c]) for c in w]
        tot = 1 + ret; held = {c: w[c] * (1 + rr[c]) / tot for c in w if not full.gone.get(c, False)}
    o = pd.DataFrame(out, columns=['m', 'ret', 'n', 'new']).set_index('m'); o.index = pd.PeriodIndex(o.index, freq='M').to_timestamp(); return (o, pd.DataFrame(tr, columns=['m', 'code', 'ret'])) if detail else o.ret[:-1]
full = pd.read_parquet(D / 'tw_month.parquet'); full['tk'] = tick('tw', full.open.fillna(full.close).fillna(10)) / full.open.fillna(full.close).fillna(10); LK = {m: h.drop_duplicates('code').set_index('code')[['ret', 'gone', 'tk']] for m, h in full.groupby('m')}
def st(s): e = (1 + s).cumprod(); n = len(s) / 12; return dict(cagr=round(100 * (e.iloc[-1] ** (1 / n) - 1), 1), sharpe=round(s.mean() / s.std() * 12 ** .5, 2), dd=round(100 * (1 - e / e.cummax()).max(), 1))
if __name__ == '__main__':
    y0 = int(X.y[X.p_sue.notna()].min()) + 2; X['S_fitS'] = fit(SALES, y0); X['S_fitA'] = fit(SALES + PRICE, y0); mk = X[X.can].groupby('m').ret.mean(); mk.index = pd.PeriodIndex(mk.index, freq='M').to_timestamp(); mk = mk[:-1]; print('list, no costs', st(mk[str(y0):]), years(mk[str(y0):])); R = {}
    for c in ('S_sue', 'S_sales', 'S_mix', 'S_fitS', 'S_fitA'):
        for K in (10, 20, 40):
            for keep in (1, 2, 4): s = book(c, K, keep); s = s[s.index >= X[X[c].notna()].d2.min() - pd.Timedelta(days=31)]; R[f'{c}_{K}_{keep}'] = s; s = s[str(y0):]; print(f'{c}_{K}_{keep}', st(s), years(s), flush=True)
    log(f'taiwan sales books amin {amin:.0f}', len(R)); pd.DataFrame(R).to_parquet(D / 'books_tw.parquet'); X.to_parquet(D / 'tw_scored.parquet')
    for key in ('sharpe', 'ret'): s, pk = rolling(R, y0 + 1, key); print('ROLLING', key, st(s), years(s), pk, 'corr with list', round(s.corr(mk), 2)); print('  list same years', st(mk[s.index[0]:]))
