"""Shared pieces: prices, seasonal norms, simulator, trial log.
Weights W are known at the close of day t, filled at the close of t+1, and earn from day t+2 on. Futures returns are over cash."""
import sys, warnings, numpy as np, pandas as pd
from pathlib import Path
warnings.filterwarnings("ignore")
H = Path(__file__).parent; D = H / "data"; R20 = H.parents[1] / "round20"; REV = R20 / "review_macro_new/data"; ANN = np.sqrt(252)
R0 = pd.read_parquet(REV / "fut.parquet"); R0.index = R0.index.astype("datetime64[ns]"); META = pd.read_csv(REV / "meta.csv").set_index("i"); DAYS = R0["1990":].index
sr = lambda y: float(y.mean() / y.std() * ANN) if len(y.dropna()) > 60 and y.std() > 0 else np.nan
def stat(y):
    y = y.dropna(); e = (1 + y).cumprod(); n = len(y) / 252
    return dict(cagr=round(100 * (e.iloc[-1] ** (1 / n) - 1), 2), vol=round(100 * y.std() * ANN, 2), sr=round(sr(y), 2), dd=round(100 * (1 - e / e.cummax()).max(), 1))
def vol(r): return r.ewm(halflife=30, min_periods=40).std() * ANN
def unit(f, n=750, mn=200, cap=2): return (f / f.abs().rolling(n, min_periods=mn).mean().shift(1)).clip(-cap, cap)
def daily(s, lag, limit=15, days=None):
    """Weekly series dated by its week, readable `lag` calendar days later, as a daily series."""
    days = DAYS if days is None else days; s = s.dropna().copy(); s.index = pd.DatetimeIndex(s.index).astype("datetime64[ns]") + pd.Timedelta(days=lag); s = s[~s.index.duplicated(keep="last")]
    return s.reindex(days.union(s.index)).ffill(limit=limit).reindex(days)
def anom(v, yrs=5, w=2, need=.6):
    """Weekly series (every 7 days): value less the mean of the same week +-w in the years before."""
    n = pd.concat([v.shift(round(52.18 * y) + d) for y in range(1, yrs + 1) for d in range(-w, w + 1)], axis=1)
    return v - n.mean(axis=1).where(n.notna().sum(axis=1) >= need * n.shape[1])
def weekly(s, freq="7D"):
    s = s.sort_index(); return s.reindex(pd.date_range(s.index[0], s.index[-1], freq=freq))
def futcost(cols):
    y = DAYS.year; mult = np.where(y < 2000, 3., np.where(y < 2010, 2., 1.))
    c = pd.DataFrame(np.outer(mult, META.costbp[cols] / 1e4), DAYS, cols); return c, c * (2 * META.ryr[cols] / 252)
def run(W, k=1.0, lag=2, ret=None, cost=None, hold=None, parts=False):
    r = R0.reindex(DAYS)[W.columns] if ret is None else ret.reindex(W.index)[W.columns]; h = W.shift(lag).fillna(0)
    if cost is None: cost, hold = futcost(W.columns)
    y = h * r.fillna(0) - k * (h.diff().abs() * cost) - k * h.abs() * (0 if hold is None else hold)
    return y if parts else y.sum(axis=1)
def size(f, risk=.10, ret=None):
    """Equal risk a market, before any book-level scaling."""
    v = vol(R0.reindex(DAYS)[f.columns] if ret is None else ret); n = f.notna().sum(axis=1).clip(lower=1)
    return (f * risk / v).div(np.sqrt(n), axis=0).where(f.notna())
LOG = H / "trials.csv"
def log(fam, ver, y, y2=None):
    row = f"{fam},{str(ver).replace(',', ';')},"
    old = LOG.read_text() if LOG.exists() else ""
    if not old: LOG.write_text("family,version,start,end,sharpe,sharpe_2x,sr_to_2009,sr_10_17,sr_18_26\n")
    if "\n" + row in old: return
    with open(LOG, "a") as fh:
        fh.write(row + f"{str(y.index[0])[:10]},{str(y.index[-1])[:10]},{sr(y):.3f},{sr(y2) if y2 is not None else np.nan:.3f},{sr(y[:'2009']):.3f},{sr(y['2010':'2017']):.3f},{sr(y['2018':]):.3f}\n")
def live(y): nz = y[y != 0]; return y[nz.index[0]:] if len(nz) else y
def show(name, y, g=None, y2=None):
    y = live(y); print(f"{name[:46]:46s} {str(y.index[0])[:4]} net {sr(y):5.2f}  2x {sr(y2[y.index[0]:]) if y2 is not None else np.nan:5.2f} gross {sr(g[y.index[0]:]) if g is not None else np.nan:5.2f} | <00 {sr(y[:'1999']):5.2f} 00s {sr(y['2000':'2009']):5.2f} 10-17 {sr(y['2010':'2017']):5.2f} 18-26 {sr(y['2018':]):5.2f}", flush=True)
def test(fam, ver, f, ret=None, cost=None, hold=None, quiet=False):
    """f: forecast by market in units (about -2..2), known at close t."""
    W = size(f, ret=ret); a = dict(ret=ret, cost=cost, hold=hold); y = run(W, **a); y2 = run(W, k=2., **a); g = run(W, k=0., **a); L = live(y)
    log(fam, ver, L, y2[L.index[0]:]);
    if not quiet: show(f"{fam}: {ver}", y, g, y2)
    return y, y2
if __name__ == "__main__":     # self-check: a forecast made from tomorrow's return must not earn it, and must when allowed to peek
    r = R0.reindex(DAYS)[["CORN"]].fillna(0); W = np.sign(r) * .1; assert abs(sr(run(W, k=0))) < .6; assert sr(run(W.shift(-2), k=0)) > 10; print("ok")
