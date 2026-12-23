"""Taiwan sales books on arrays: the same three fixed scores as tw_book.py (no fitting), on any board and years, with dead companies given random sales scores,
random picks, doubled costs and a sales-tax-dividend-tax charge.   tw2.py <sii|otc> <first year> <last year> [min traded value]"""
from lib import *
COST = COMM['tw']; TAX = .003
def both():
    """the two boards as one list; a company that moves from TPEx to the main board is sold there at the open instead of being written off"""
    a, o = pd.read_parquet(D / 'tw_month.parquet'), pd.read_parquet(D / 'tw_month_otc.parquet'); ms = sorted(a.m.unique()); nx = dict(zip(ms, ms[1:])); X = pd.concat([o, a]).drop_duplicates(['m', 'code'], keep='last')
    k = pd.Series(X.open.to_numpy(), pd.MultiIndex.from_arrays([X.m, X.code])); g = X.gone.to_numpy(); to = k.reindex(pd.MultiIndex.from_arrays([X.m.map(nx), X.code])).to_numpy(); q = g & (to > 0) & (X.open > 0).to_numpy(); X.loc[q, 'ret'] = to[q] / X.open.to_numpy()[q] - 1; X.loc[q, 'gone'] = False; print('moved boards', int(q.sum())); return X.reset_index(drop=True)
class B2:
    def __init__(s, board, y0, y1, amin=1e7):
        X = pd.read_parquet(D / f'tw_month{"_otc" if board == "otc" else ""}.parquet') if board != 'both' else both(); X['small'] = -np.log(X.val.clip(lower=1)); X['ep'] = np.where(X.pe > 0, 1 / X.pe, 0) if board != 'otc' else np.nan
        y = X.m.str[:4].astype(int); gone_ = X.groupby('code').m.max(); died = set(gone_.index[gone_ < X.m.max()]); X = X[(y >= y0) & (y <= y1)]; s.ms = sorted(X.m.unique()); s.codes = np.sort(X.code.unique()); s.X = X; s.i, s.j = np.searchsorted(s.ms, X.m), np.searchsorted(s.codes, X.code)
        g = lambda v: s.grid(v); s.ret, s.open_, s.val, s.close = g(X.ret), g(X.open), g(X.val), g(X.close); s.tk = tick('tw', np.nan_to_num(s.open_, nan=1.0)) / np.where(s.open_ > 0, s.open_, np.nan); s.gone = np.nan_to_num(g(X.gone.astype(float))) > 0
        s.can = (s.open_ > 0) & (g(X.gap) < np.where(np.array(s.ms) < '2015-06', .068, .098)[:, None]) & (g(X.a) > 0); s.uni = (s.val >= amin) & np.isfinite(s.close); s.d2 = X.groupby('m').d2.max().reindex(s.ms).to_numpy(); s.dead = np.isin(s.codes, list(died))
        s.F = {f: g(X[f]) for f in ('sue', 'rec', 'acc1', 'yoy', 'ep', 'mom6', 'mom1', 'mom12', 'small')}; s.build()
    def grid(s, v): a = np.full((len(s.ms), len(s.codes)), np.nan); a[s.i, s.j] = np.asarray(v, dtype=float); return a
    def build(s, impute=None):
        """scores; impute = random generator: names without sales that later died get a slowly changing random rank"""
        p = {f: ranks(v, s.uni) for f, v in s.F.items()}; miss = s.uni & ~np.isfinite(p['sue']) & s.dead[None]
        if impute is not None:
            z = impute.standard_normal(s.uni.shape);
            for t in range(1, len(z)): z[t] = .6 * z[t - 1] + .8 * z[t]
            u = ranks(z, np.ones_like(s.uni))
            for f in ('sue', 'rec', 'acc1', 'yoy'): p[f] = np.where(miss, u, p[f])
        ok = np.isfinite(p['sue']); m = lambda fs: np.where(ok, np.nanmean(np.stack([p[f] for f in fs]), 0), np.nan); s.p = p; s.miss = miss
        s.S = dict(sue=np.where(ok, p['sue'], np.nan), sales=m(['sue', 'rec', 'acc1', 'yoy']), mix=m(['sue', 'rec', 'acc1', 'yoy', 'ep', 'mom6']))
    def list_(s, need='sue'): q = s.uni & s.can & np.isfinite(s.ret) & (np.isfinite(s.F['sue']) if need else True); return s.ser(np.where(q.any(1), np.nanmean(np.where(q, s.ret, np.nan), 1), 0))
    def ser(s, r): return pd.Series(np.asarray(r)[:-1], pd.DatetimeIndex(s.d2[:-1]))
    def book(s, S, K, keep=2.0, cx=1.0, extra=0.0, detail=False):
        T = len(s.ms); held, out, turn, log_ = {}, np.zeros(T), np.zeros(T), []
        for t in range(T):
            v = S[t]; ok = np.where(np.isfinite(v))[0]; o = ok[np.argsort(-v[ok], kind='stable')]; rk = {c: k for k, c in enumerate(o)}
            stay = [c for c in held if rk.get(c, 10 ** 9) < keep * K]; hs = set(held); new = [c for c in o[:int(4 * K) + 50] if s.can[t, c] and c not in hs][:K - len(stay)]
            tk = np.where(np.isfinite(s.tk[t]), s.tk[t], .003); w = 1 / K; sold = [c for c in held if c not in stay]
            cost = sum(held[c] * (COST + TAX + tk[c] + extra) for c in sold) + sum(w * (COST + tk[c] + extra) for c in new) + sum(abs(held[c] - w) * .002 for c in stay)
            nm = stay + new; rr = np.nan_to_num(s.ret[t, nm]) if nm else np.zeros(0); out[t] = w * rr.sum() - cost * cx; turn[t] = len(new) / K; held = {c: w * (1 + r) / (1 + out[t]) for c, r in zip(nm, rr) if not s.gone[t, c]}
            if detail: log_ += [(t, c, r) for c, r in zip(nm, rr)]
        r = s.ser(out); return (r, turn, log_) if detail else r
def st(s): e = (1 + s).cumprod(); n = len(s) / 12; return dict(cagr=round(float(100 * (e.iloc[-1] ** (1 / n) - 1)), 1), sharpe=round(float(s.mean() / s.std() * 12 ** .5), 2), dd=round(float(100 * (1 - e / np.maximum(e.cummax(), 1)).max()), 1))
if __name__ == '__main__':
    board, y0, y1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); amin = float(sys.argv[4]) if len(sys.argv) > 4 else 1e7; b = B2(board, y0, y1, amin); first = np.where(np.isfinite(b.S['sue']).sum(1) > 100)[0][0]; f0 = b.ser(np.zeros(len(b.ms))).index[first]
    cut = lambda s: s[f0:]; print(board, y0, y1, 'first scored month', b.ms[first], 'scored names a month', int(np.isfinite(b.S['sue'][first:]).sum(1).mean()), 'dead without sales', int(b.miss[first:].sum(1).mean()))
    L0, L1 = cut(b.list_(None)), cut(b.list_()); print('whole list  ', st(L0), years(L0)); print('list with sales', st(L1)); dr = b.ret[first:][b.miss[first:]]; print('dead names a month %.2f%% against %.2f%% for the scored' % (100 * np.nanmean(dr), 100 * np.nanmean(b.ret[first:][np.isfinite(b.S['sue'][first:])])))
    n = 0; R = {}
    for c in ('sue', 'sales', 'mix'):
        for K in (10, 20, 40):
            for keep in (1, 2, 4): n += 1; R[f'{c}_{K}_{keep}'] = r = cut(b.book(b.S[c], K, keep)); print(f'{c}_{K}_{keep}', st(r), '2x', st(cut(b.book(b.S[c], K, keep, 2)))['cagr'], years(r), flush=True)
    pd.DataFrame(R).to_parquet(D / f'tw2_{board}_{y0}_{y1}.parquet'); rng = np.random.default_rng(1)
    for c, K, keep in (('sue', 40, 2), ('mix', 20, 4), ('mix', 40, 4)):
        S = b.S[c]; q = np.isfinite(S); pc = pd.DataFrame(S).rank(axis=1, pct=True).to_numpy(); a, d = pc[:-1].ravel(), pc[1:].ravel(); k = np.isfinite(a) & np.isfinite(d); rho = np.corrcoef(a[k], d[k])[0, 1]; out = []
        for _ in range(100):
            z = rng.standard_normal(S.shape)
            for t in range(1, len(z)): z[t] = rho * z[t - 1] + (1 - rho ** 2) ** .5 * z[t]
            out.append(st(cut(b.book(np.where(q, z, np.nan), K, keep))))
        o = pd.DataFrame(out); own = st(R[f'{c}_{K}_{keep}']); print(f'random picks for {c}_{K}_{keep} (score keeps {rho:.2f} a month): cagr 5/50/95/max', o.cagr.quantile([.05, .5, .95, 1]).round(1).tolist(), 'own', own['cagr'], 'beaten by', int((o.cagr >= own['cagr']).sum()), 'of 100', flush=True)
    for k in range(5):
        b.build(np.random.default_rng(10 + k)); print('dead names scored at random:', {f'{c}_{K}_{keep}': st(cut(b.book(b.S[c], K, keep)))['cagr'] for c, K, keep in (('sue', 40, 2), ('mix', 20, 4), ('mix', 40, 4), ('sales', 20, 4))}, flush=True)
    log(f'taiwan fixed sales books {board} {y0}-{y1} amin {amin:.0f}', n)
