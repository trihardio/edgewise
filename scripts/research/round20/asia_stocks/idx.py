"""Group indices for calendar work: close-to-close, overnight and open-to-close returns of liquid groups a day. idx.py <mkt> <min a20> -> data/idx_<mkt>.parquet"""
from lib import *
mkt, amin = sys.argv[1], float(sys.argv[2]); P = Panel(mkt); KR = (P.p / 'M.npy').exists(); T = len(P.dates); A = pd.DataFrame(np.array(P.A)); a20 = A.rolling(20, min_periods=10).median().shift(1).to_numpy('float32'); del A
size = np.array(P.M) if KR else a20.copy()  # size = market value where known, else traded value
if KR: size = np.vstack([np.full((1, P.n), np.nan, 'float32'), size[:-1]])
r, o, c = np.array(P.R), np.array(P.O), np.array(P.C); ok = (o > 0) & np.isfinite(r); on = np.where(ok, np.clip((1 + r) * o / c - 1, -.3, .3), np.nan).astype('float32'); r = np.clip(r, -.6, .6); liq = a20 >= amin; size[~liq] = np.nan
q = pd.DataFrame(size).rank(axis=1, pct=True).to_numpy('float32'); G = {'all': liq, 'big': q > .9, 'mid': (q > .5) & (q <= .9), 'small': q <= .5}
if KR: Q = np.array(P.Q); G |= {'kospi': liq & (Q == 0), 'kosdaq': liq & (Q == 1)}
out = {}
for g, m in G.items():
    k = m & ok; n = np.maximum(k.sum(1), 1); out[f'{g}_r'] = np.where(k, r, 0).sum(1) / n; out[f'{g}_on'] = np.where(k, on, 0).sum(1) / n; out[f'{g}_n'] = k.sum(1)
w = np.where(liq & ok & (q > .9), size, 0); out['vw_r'] = (w * np.nan_to_num(r)).sum(1) / np.maximum(w.sum(1), 1e-9); out['vw_on'] = (w * np.nan_to_num(on)).sum(1) / np.maximum(w.sum(1), 1e-9)
X = pd.DataFrame(out, P.dates).iloc[21:]; X.to_parquet(D / f'idx_{mkt}.parquet')
for g in [*G, 'vw']: s = X[f'{g}_r']; n = X[f'{g}_on']; d = (1 + s) / (1 + n) - 1; print(f'{g:7s} all {stats(s)} overnight {stats(n)["cagr"]} day {stats(d)["cagr"]} |', years(s))
