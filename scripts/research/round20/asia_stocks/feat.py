"""Weekly table of facts known at the close of the last session of each week, with the return from the next open to the open a week later (fw1),
and four weeks later (fw4). feat.py <mkt> <min traded value a day, local money>  ->  data/feat_<mkt>.parquet"""
from lib import *
mkt, amin = sys.argv[1], float(sys.argv[2]); P = Panel(mkt); T, N = len(P.dates), P.n
wk = P.dates.to_period('W').asi8; sig = np.where(np.append(wk[1:] != wk[:-1], True))[0]; sig = sig[(sig >= 20) & (sig < T - 1)]
def roll(x, n, f='mean', mp=None): return getattr(pd.DataFrame(x).rolling(n, min_periods=mp or max(2, int(n * .6))), f)().to_numpy()
out = []
for a in range(0, N, 400):
    z = slice(a, min(N, a + 400)); C, O, H, L, R, A = [np.array(getattr(P, k)[:, z], dtype='float64') for k in 'COHLRA']
    M = np.array(P.M[:, z], dtype='float64') if mkt == 'kr' else None; S = np.array(P.S[:, z], dtype='float64') if mkt == 'kr' else None
    listed = np.isfinite(C); r = np.where(np.isfinite(R), R, 0); r[~listed] = 0; lr = np.log1p(np.clip(r, -.99, None)); PA = np.exp(np.cumsum(lr, 0))
    ok = (O > 0) & (A > 0); on = np.where(ok, (1 + r) * O / C - 1, 0); intr = np.where(ok, C / O - 1, 0); PO = np.where(ok, PA * O / C, np.nan)
    ro = pd.DataFrame(PO).bfill(limit=60).to_numpy(); lastp = PA[-1]; ro = np.where(np.isfinite(ro), ro, lastp)  # exit at the next open that trades, or at the last price
    age = np.cumsum(listed, 0); a20 = roll(np.where(listed, A, np.nan), 20, 'median'); rn = np.where(listed, r, np.nan)
    hi = pd.DataFrame(np.where(listed, PA, np.nan)).rolling(250, min_periods=60).max().to_numpy(); lo = pd.DataFrame(np.where(listed, PA, np.nan)).rolling(250, min_periods=60).min().to_numpy()
    back = lambda n: np.vstack([np.full((n, PA.shape[1]), np.nan), PA[:-n]]) if n else PA
    cap = M if M is not None else None
    F = dict(a20=a20, r1=PA / back(1) - 1, r5=PA / back(5) - 1, r20=PA / back(20) - 1, r60=PA / back(60) - 1, r120=PA / back(120) - 1, r250=PA / back(250) - 1,
        m12=back(20) / back(250) - 1, vol20=roll(rn, 20, 'std'), vol60=roll(rn, 60, 'std'), max20=roll(rn, 20, 'max'), min20=roll(rn, 20, 'min'), skew60=roll(rn, 60, 'skew'),
        hi=PA / hi, lo=PA / lo, on20=roll(np.where(listed, on, np.nan), 20, 'sum'), in20=roll(np.where(listed, intr, np.nan), 20, 'sum'), on5=roll(np.where(listed, on, np.nan), 5, 'sum'),
        shock=roll(A, 5) / roll(A, 60), shock1=A / a20, trend=A * 0 + roll(A, 20) / roll(A, 120), rng=roll(np.where(ok, (H - L) / C, np.nan), 20), clv=roll(np.where(ok & (H > L), (C - L) / (H - L), np.nan), 5),
        px=C, age=age.astype(float), ma=PA / roll(PA, 60), zero=roll((~ok).astype(float), 60), gap1=on,
        amihud=roll(np.where(ok, np.abs(r) / A, np.nan), 60) * 1e9)
    if M is not None: F |= dict(cap=M, turn20=roll(np.where(listed, A / M, np.nan), 20), turn120=roll(np.where(listed, A / M, np.nan), 120, mp=40),
        issue=np.log((S / np.vstack([np.full((250, S.shape[1]), np.nan), S[:-250]])) * 1.0) if T > 250 else S * np.nan, q=np.array(P.Q[:, z], dtype='float64'))
    if M is not None:  # shares grown beyond splits: market value growth minus price growth after splits
        F['issue'] = np.log(M / np.vstack([np.full((250, M.shape[1]), np.nan), M[:-250]])) - np.log(PA / back(250)) if T > 250 else M * np.nan
    nx = np.append(sig[1:], T - 1); e4 = np.minimum(np.searchsorted(sig, sig) + 4, len(sig) - 1)
    keep = listed[sig] & (a20[sig] >= amin) & (C[sig] > 0); w, j = np.where(keep); t = sig[w]; b = t + 1; e = np.minimum(nx[w] + 1, T - 1); f4 = np.minimum(sig[e4][w] + 1, T - 1)
    d = {k: v[t, j].astype('float32') for k, v in F.items()}
    d |= dict(w=w.astype('int16'), t=t.astype('int32'), i=(j + a).astype('int32'), buy=ok[b, j] & ~((H[b, j] == L[b, j]) & (np.abs(on[b, j]) > .05)), fw1=(ro[e, j] / PO[b, j] - 1).astype('float32'), fw4=(ro[f4, j] / PO[b, j] - 1).astype('float32'), gapn=on[b, j].astype('float32'))
    out.append(pd.DataFrame(d)); print(a, len(out[-1]), flush=True)
x = pd.concat(out).sort_values(['w', 'i']).reset_index(drop=True); x['date'] = P.dates[x.t]; x.to_parquet(D / f'feat_{mkt}.parquet'); print(x.shape, x.date.min(), x.date.max(), x.groupby(x.date.dt.year).size().to_dict())
