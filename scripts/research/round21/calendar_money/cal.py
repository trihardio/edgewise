"""Calendar helpers. A mask value True on day d means: hold from the close of the session before d to the close of d. Every date is known beforehand."""
import numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).parent / "data"
def load():
    C = pd.read_parquet(D / "tr_c.parquet"); O = pd.read_parquet(D / "tr_o.parquet"); i = C.index[C["SPY"].notna() | ((C.index < "1993-01-29") & C["^GSPC"].notna())]
    return C.loc[i], O.loc[i]
def rets(C): return C.apply(lambda s: s.dropna().pct_change().reindex(s.index)).clip(-.6, .6)
def pos(idx, freq="M"):
    p = pd.Series(idx.to_period(freq), idx); f = p.groupby(p).cumcount() + 1; b = -(p.groupby(p).cumcount(ascending=False) + 1); return f, b
def start(idx, freq, a, b): f, _ = pos(idx, freq); m = (f >= a) & (f <= b); m &= ~(pd.Series(idx.to_period(freq), idx) == idx[0].to_period(freq)); return m
def end(idx, freq, a, b):
    _, k = pos(idx, freq); m = (k >= -a) & (k <= -b); return m & ~(pd.Series(idx.to_period(freq), idx) == idx[-1].to_period(freq))
def opex(idx):
    """third Friday of each month, as a session (the Thursday when that Friday is a holiday)"""
    ms = pd.date_range(idx[0].replace(day=1), idx[-1], freq="MS"); fr = [m + pd.Timedelta(days=(4 - m.weekday()) % 7 + 14) for m in ms]
    k = idx.searchsorted(fr, side="right") - 1; return idx[k[(k >= 0) & (np.array(fr) <= idx[-1])]]
def around(idx, days, a, b):
    """sessions a..b relative to each event day (0 = the event session)"""
    k = idx.get_indexer(pd.DatetimeIndex(days)); m = np.zeros(len(idx), bool)
    for j in range(a, b + 1): z = k[k >= 0] + j; m[z[(z >= 0) & (z < len(idx))]] = True
    return pd.Series(m, idx)
def events(r, m):
    """return of each run of True days, dated by its first day"""
    m = m & r.notna(); g = (m & ~m.shift(fill_value=False)).cumsum()[m]; return r[m].groupby(g).sum().set_axis(m.index[(m & ~m.shift(fill_value=False))])
def stat(r, m, base=None):
    """mean per event in %, minus the asset's own mean on all other days times the length, with t over events"""
    e = events(r, m); n = m.sum() / max(1, len(e)); x = e - r[~m].mean() * n; return dict(n=len(e), raw=e.mean() * 100, ex=x.mean() * 100, t=x.mean() / x.std() * len(x) ** .5 if len(x) > 3 else np.nan, win=(e > 0).mean() * 100)
