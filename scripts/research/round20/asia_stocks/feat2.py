"""Weekly table of facts known at the close of the last session of each week, with the return from the next open to the open a week later (fw1),
and four weeks later (fw4). feat2.py <mkt> <min traded value a day, local money>  ->  data/feat_<mkt>.parquet
Same facts as feat.py plus the stock's own return over the same weeks of earlier years (sea*), in smaller blocks for 20 years of data."""
from lib import *
mkt, amin = sys.argv[1], float(sys.argv[2]); P = Panel(mkt); T, N = len(P.dates), P.n; KR = (P.p / 'M.npy').exists()
wk = P.dates.to_period('W').asi8; sig = np.where(np.append(wk[1:] != wk[:-1], True))[0]; sig = sig[(sig >= 20) & (sig < T - 1)]
nx = np.append(sig[1:], T - 1); e4 = np.minimum(np.arange(len(sig)) + 4, len(sig) - 1)
yb = [P.dates.searchsorted(P.dates - pd.DateOffset(years=k)) for k in range(1, 6)]  # the same calendar day k years back
nan = np.nan
def roll(x, n, f='mean', mp=None): return getattr(pd.DataFrame(x).rolling(n, min_periods=mp or max(2, int(n * .6))), f)().to_numpy()
def lag(x, n): return np.vstack([np.full((n, x.shape[1]), nan), x[:-n]]) if n < T else np.full_like(x, nan)
out = []
for a in range(0, N, 150):
    z = slice(a, min(N, a + 150)); g = lambda k: np.array(getattr(P, k)[:, z], dtype='float64')
    C, O, H, L, R, A = [g(k) for k in 'COHLRA']; listed = np.isfinite(C)
    if not listed.any(): continue
    r = np.where(np.isfinite(R) & listed, R, 0); PA = np.exp(np.cumsum(np.log1p(np.clip(r, -.99, None)), 0)); ok = (O > 0) & (A > 0)
    on = np.where(ok, (1 + r) * O / C - 1, 0); intr = np.where(ok, C / O - 1, 0); PO = np.where(ok, PA * O / C, nan)
    ro = pd.DataFrame(PO).bfill(limit=60).to_numpy(); ro = np.where(np.isfinite(ro), ro, PA[-1])  # exit at the next open that trades, or at the last price
    age = np.cumsum(listed, 0); LA = np.where(listed, A, nan); a20 = roll(LA, 20, 'median')
    if not (a20[sig] >= amin).any(): continue
    rn, PL = np.where(listed, r, nan), np.where(listed, PA, nan); F = {}
    keep = listed[sig] & (a20[sig] >= amin) & (C[sig] > 0); w, j = np.where(keep); t = sig[w]; b = t + 1
    def add(k, v): F[k] = v[t, j].astype('float32')
    add('a20', a20); add('px', C); add('age', age.astype(float)); add('gap1', on)
    for k in (1, 5, 20, 60, 120, 250): add(f'r{k}', PA / lag(PA, k) - 1)
    add('m12', lag(PA, 20) / lag(PA, 250) - 1); add('vol20', roll(rn, 20, 'std')); add('vol60', roll(rn, 60, 'std')); add('max20', roll(rn, 20, 'max')); add('min20', roll(rn, 20, 'min')); add('skew60', roll(rn, 60, 'skew'))
    add('hi', PA / roll(PL, 250, 'max', 60)); add('lo', PA / roll(PL, 250, 'min', 60)); add('ma', PA / roll(PA, 60))
    lon, lin = np.where(listed, on, nan), np.where(listed, intr, nan); add('on20', roll(lon, 20, 'sum')); add('in20', roll(lin, 20, 'sum')); add('on5', roll(lon, 5, 'sum')); add('on120', roll(lon, 120, 'sum')); add('in120', roll(lin, 120, 'sum'))
    a5, a60, a120 = roll(A, 5), roll(A, 60), roll(A, 120); add('shock', a5 / a60); add('shock1', A / a20); add('trend', roll(A, 20) / a120)
    add('rng', roll(np.where(ok, (H - L) / C, nan), 20)); add('clv', roll(np.where(ok & (H > L), (C - L) / (H - L), nan), 5)); add('zero', roll((~ok).astype(float), 60)); add('amihud', roll(np.where(ok, np.abs(r) / A, nan), 60) * 1e9)
    ss = []
    for u in yb:
        v = PA[np.minimum(u + 20, T - 1)] / PA[u] - 1; v[u < 5] = nan; v[~(listed[u] & (age[u] > 5))] = nan; ss.append(v)
    s3 = np.stack(ss); n = np.isfinite(s3).sum(0); add('sea1', ss[0]); add('sea5', np.where(n >= 2, np.nansum(s3, 0) / np.maximum(n, 1), nan)); add('seaw', np.where(n >= 3, (s3 > 0).sum(0) / np.maximum(n, 1), nan)); del s3, ss
    if KR:
        M = g('M'); tv = np.where(listed, A / M, nan); add('cap', M); add('turn20', roll(tv, 20)); add('turn120', roll(tv, 120, mp=40)); add('issue', np.log(M / lag(M, 250)) - np.log(PA / lag(PA, 250))); F['q'] = np.array(P.Q[:, z], dtype='float32')[t, j]
    e = np.minimum(nx[w] + 1, T - 1); f4 = np.minimum(sig[e4][w] + 1, T - 1)
    F |= dict(w=w.astype('int16'), t=t.astype('int32'), i=(j + a).astype('int32'), buy=ok[b, j] & ~((H[b, j] == L[b, j]) & (np.abs(on[b, j]) > .05)), fw1=(ro[e, j] / PO[b, j] - 1).astype('float32'),
              fw4=(ro[f4, j] / PO[b, j] - 1).astype('float32'))
    out.append(pd.DataFrame(F))
x = pd.concat(out).sort_values(['w', 'i']).reset_index(drop=True); x['date'] = P.dates[x.t]; x.to_parquet(D / f'feat_{mkt}.parquet')
print(x.shape, x.date.min(), x.date.max(), x.groupby(x.date.dt.year).size().to_dict())
