"""Shared loader of lab ndx_earnings: compact US panel, hedged returns, results releases, peers. Session t: decisions use the close of t, fills are the open of t+1 unless said otherwise."""
import sys; sys.dont_write_bytecode = True
import numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parent / "data"
z = np.load(D / "pan.npz"); days, ys, nas, sic, last, end, src, mem, qqq, spy, bil = (z[k] for k in ("days", "ys", "nas", "sic", "last", "end", "src", "mem", "qqq", "spy", "bil")); T, N = len(days), len(ys)
sy = np.load(D / "sym.npz"); ys, nas = sy["ys"], sy["nas"]
R, P, O, DV, MC = (np.load(D / f"pan_{k}.npy", mmap_mode="r") for k in ("R", "P", "O", "DV", "MC"))
yr = days.astype("datetime64[Y]").astype(int) + 1970; mon = days.astype("datetime64[M]").astype(int)
def cached(name, f):
    p = D / f"{name}.npy"
    if not p.exists(): x = f(); np.save(D / f"{name}.tmp.npy", x); (D / f"{name}.tmp.npy").rename(p)
    return np.load(p, mmap_mode="r")
def _facts():
    """evening facts: dv20 (median dollar volume), sd60, beta to QQQ over 250 sessions shrunk towards 1"""
    r = np.clip(np.array(R), -.95, 3).astype("f4"); live = np.arange(T)[:, None] <= last; r[~live] = np.nan; r[~np.isfinite(np.array(P)) & (r == 0)] = np.nan
    f = pd.DataFrame(np.clip(r, -.25, .25)); q = pd.Series(qqq); np.save(D / "sd60.npy", f.rolling(60, min_periods=30).std().values.astype("f4"))
    w = 250; m = f.rolling(w, min_periods=120).mean().values; mq = q.rolling(w, min_periods=120).mean().values[:, None]; c = f.mul(q, axis=0).rolling(w, min_periods=120).mean().values - m * mq; v = q.rolling(w, min_periods=120).var().values[:, None]; b = np.clip(.3 + .7 * c / v, 0, 3); np.save(D / "beta.npy", b.astype("f4"))
    np.save(D / "dv20.npy", pd.DataFrame(np.array(DV)).rolling(20, min_periods=10).median().values.astype("f4"))
def facts():
    if not (D / "dv20.npy").exists(): _facts()
    return (np.load(D / f"{k}.npy", mmap_mode="r") for k in ("sd60", "beta", "dv20"))
def tstat(x, day):
    """mean and t with one observation per day group (sum of deviations clustered)"""
    x = np.asarray(x, float); ok = np.isfinite(x); x = x[ok]; day = np.asarray(day)[ok]
    if len(x) < 20: return np.nan, np.nan, len(x), 0
    mu = x.mean(); g = pd.Series(x - mu).groupby(day).sum().values; return mu, mu / (np.sqrt((g ** 2).sum()) / len(x)), len(x), len(g)
def cum(x): return np.vstack([np.zeros((1,) + x.shape[1:], "f4"), np.cumsum(x, 0, dtype="f8").astype("f4")])
def _abn():
    """abnormal log-ish daily return: r - beta(yesterday) * qqq, zero without a print"""
    sd, be, dv = facts(); b = np.vstack([np.ones((1, N), "f4"), np.nan_to_num(np.array(be[:-1]), nan=1.)]); r = np.clip(np.array(R), -.95, 3); r[~np.isfinite(r)] = 0; return (r - b * qqq[:, None].astype("f4")).astype("f4")
def abn(): return cached("abn", _abn)
def cabn(): return cached("cabn", lambda: cum(np.array(abn())))        # C[t+1]-C[s] = sum of days s..t
qo = np.load(D / "qo.npz"); QO = qo["QQQ"]                                            # open/close of the same session
def events():
    """results releases, one per company (ticker) and season; copies of a company under a second SEC number dropped"""
    k = pd.read_parquet(D / "ev1.parquet"); s = pd.Series(np.where(ys[k.q] == "", k.q.astype(str), ys[k.q])); return k[~pd.DataFrame({"s": s.values, "t": k.rd.values}).duplicated().values].reset_index(drop=True)
def _oc():
    """abnormal return from the open to the close of the same session; nan without an opening price"""
    sd, be, dv = facts(); b = np.vstack([np.ones((1, N), "f4"), np.nan_to_num(np.array(be[:-1]), nan=1.)]); o = np.array(O); o[~(o > .3) | (o > 3)] = np.nan; return ((1 / o - 1) - b * (1 / QO - 1)[:, None].astype("f4")).astype("f4")
def oc(): return cached("oc", _oc)
