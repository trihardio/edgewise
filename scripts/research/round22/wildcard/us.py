"""US panel of round 19 (12,842 issuers, dead ones in, 2010 to 2026-12-21) and one honest cross-section test.
Signal S[t, j] is known before the open of day t. Return: close of day t to close of day t+h (one full session of delay), total return, dead names booked by terminal()."""
import sys, numpy as np, pandas as pd, duckdb
from pathlib import Path
H = Path(__file__).parent; D = H / "data"; U = H.parents[1] / "round19/us_factory/data"
sys.path.insert(0, str(H.parents[1] / "round19/us_factory"))
import lib
days, ciks, R, P, DV, T, N = lib.days, lib.ciks, lib.R, lib.P, lib.DV, lib.T, lib.N
MC, DV20 = np.load(U / "MC.npy", mmap_mode="r"), np.load(U / "DV20.npy", mmap_mode="r")
RX = np.load(H.parent / "us_books_2/data/RX.npy", mmap_mode="r")  # repaired by lab us_books_2: empty on days without a real print
RT = lib.terminal(RX)
def fwd(t, h):
    """total return of every issuer from the close of day t to the close of day t+h"""
    return np.expm1(np.log1p(np.clip(np.nan_to_num(RT[t + 1:t + 1 + h]), -.95, 5)).sum(0))
def ok(t, mc=(3e8, 1e13), dv=2e6, px=3):
    a = np.nan_to_num(np.array(MC[t - 1])); return (a >= mc[0]) & (a < mc[1]) & (np.nan_to_num(np.array(DV20[t - 1])) > dv) & (np.nan_to_num(np.array(P[t - 1])) > px) & (np.array(lib.LAST) >= t)
def tst(x): x = np.asarray(x, float); x = x[np.isfinite(x)]; return x.mean() / x.std(ddof=1) * len(x) ** .5 if len(x) > 2 else np.nan
def xsec(get, ts, h, q=5, **u):
    """get(t) -> signal vector (nan = none). Per date: mean forward return of each group less the universe mean."""
    out = []
    for t in ts:
        if t + h >= T: continue
        s = np.asarray(get(t), float); m = ok(t, **u) & np.isfinite(s)
        if m.sum() < 5 * q: continue
        f = fwd(t, h)[m]; k = np.minimum((pd.Series(s[m]).rank(method="first", pct=True).values * q).astype(int), q - 1); b = f.mean()
        out.append([days[t], m.sum(), b, *[f[k == i].mean() - b for i in range(q)]])
    return pd.DataFrame(out, columns=["d", "n", "mkt", *range(q)])
def show(name, x, h, step):
    q = x.shape[1] - 3; y = pd.to_datetime(x.d).dt.year; k = max(1, round(h / step)); a, b = x[0], x[q - 1]
    tt = lambda s: tst(s) / k ** .5
    e = y < 2018
    print(f"{name}: dates {len(x)} names {x.n.mean():.0f} | low {a.mean()*1e4:+.0f}bp (t {tt(a):.1f}) high {b.mean()*1e4:+.0f}bp (t {tt(b):.1f}) | groups {[round(x[i].mean()*1e4) for i in range(q)]} | high to 2017 {b[e].mean()*1e4:+.0f} since {b[~e].mean()*1e4:+.0f}; low {a[e].mean()*1e4:+.0f} / {a[~e].mean()*1e4:+.0f}", flush=True)
