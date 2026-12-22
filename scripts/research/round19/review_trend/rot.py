"""Own rebuild of the strongest-coin rotation from its written description. python rot.py grid -> data/grid.npz"""
import ctypes, itertools, subprocess, sys, time
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent
so = H / "data/sim.so"
if not so.exists() or so.stat().st_mtime < (H / "sim.c").stat().st_mtime:
    subprocess.check_call(["cc", "-O2", "-shared", "-fPIC", "-o", str(so), str(H / "sim.c")])
L = ctypes.CDLL(str(so)); D = np.ctypeslib.ndpointer(np.float64, flags="C"); I = np.ctypeslib.ndpointer(np.int32, flags="C")
L.sim.argtypes = [ctypes.c_int, ctypes.c_int, D, D, I, D, D, ctypes.c_double, D, D, D]
B = np.ctypeslib.ndpointer(np.uint8, flags="C")
L.weights.argtypes = [ctypes.c_int, ctypes.c_int, I, ctypes.c_void_p, B, ctypes.c_int, ctypes.c_int, D]
L.sim.restype = L.weights.restype = None

import os
Z = np.load(H / "data" / os.environ.get("PANEL", "panel.npz")); names = Z["names"]; dates = pd.to_datetime(Z["dates"])
op, cl, qv = (np.ascontiguousarray(Z[k]) for k in ("open", "close", "qv")); T, N = cl.shape
last = np.array([np.flatnonzero(np.isfinite(cl[:, i]))[-1] for i in range(N)], np.int32)
base = np.array([n.split("#")[0] for n in names]); btc, eth = (int(np.flatnonzero(names == s)[0]) for s in ("BTCUSDT", "ETHUSDT"))
COST = np.where(np.isin(base, ["BTCUSDT", "ETHUSDT"]), 0.0012, 0.0020)   # 0.10% fee + 2 or 10 bps slippage a side
LB = {"14": [14], "30": [30], "60": [60], "90": [90], "fast": [7, 14, 28], "mid": [14, 30, 60, 90], "slow": [60, 120, 200]}
GATES = ("none", "btc100", "alt50", "both"); US = (2, 5, 10, 20, 50, 100, 200); KS = (1, 2, 3, 5, 10)

def onbars(f):
    """apply f to each coin's own bars, so a one-day halt does not blank a window"""
    out = np.full((T, N), np.nan)
    for i in range(N):
        b = np.flatnonzero(np.isfinite(cl[:, i])); out[b, i] = f(i, b)
    return out
lc = np.log(cl)
def mom(n): return onbars(lambda i, b: pd.Series(lc[b, i]).diff(n).to_numpy())
MQ = onbars(lambda i, b: pd.Series(qv[b, i]).rolling(30).median().to_numpy())
VOL = onbars(lambda i, b: pd.Series(lc[b, i]).diff().rolling(30).std().to_numpy())
MULT = np.minimum(1.0, 0.60 / (VOL * np.sqrt(365))); MULT = np.ascontiguousarray(np.where(np.isfinite(MULT), MULT, 0.0))
RANK = np.full((T, N), 9999, np.int32)
for t in range(T):
    ok = np.flatnonzero(np.isfinite(MQ[t])); RANK[t, ok[np.argsort(-MQ[t, ok], kind="stable")]] = np.arange(len(ok))

def gates():
    c = pd.Series(cl[:, btc]); g1 = (c > c.rolling(100).mean()).to_numpy()
    r = np.exp(np.vstack([np.full(N, np.nan), np.diff(lc, axis=0)])) - 1
    alt = np.zeros(T)
    for t in range(1, T):
        m = MQ[t - 1].copy(); m[[btc, eth]] = np.nan; ok = np.flatnonzero(np.isfinite(m) & np.isfinite(r[t]))
        if len(ok): alt[t] = r[t, ok[np.argsort(-m[ok])[:50]]].mean()
    a = pd.Series(np.cumprod(1 + alt)); g2 = (a > a.rolling(50).mean()).to_numpy()
    return {"none": np.ones(T, np.uint8), "btc100": g1.astype(np.uint8), "alt50": g2.astype(np.uint8), "both": (g1 & g2).astype(np.uint8)}
GATE = gates()
MOM = {k: (mom(v[0]) if len(v) == 1 else np.mean([mom(n) / np.sqrt(n) for n in v], axis=0)) for k, v in LB.items()}

def tops(U, lb, adj):
    m = MOM[lb]; s = m / VOL if adj else m; ok = (RANK < U) & (m > 0) & np.isfinite(s)
    s = np.where(ok, s, -np.inf); o = np.argsort(-s, axis=1, kind="stable")[:, :10].astype(np.int32)
    o[~np.isfinite(np.take_along_axis(s, o, 1))] = -1; return np.ascontiguousarray(o)
VERS = [dict(U=U, K=K, lb=lb, gate=g, H=h, vt=v, adj=a) for U in US for lb in LB for a in (False, True) for K in KS if K <= U
        for g in GATES for h in (1, 7) for v in (False, True)]
_top = {}
def weights(v, W=None):
    k = (v["U"], v["lb"], v["adj"])
    if k not in _top: _top[k] = tops(*k)
    if W is None: W = np.empty((T, N))
    L.weights(T, N, _top[k], MULT.ctypes.data if v["vt"] else None, GATE[v["gate"]], v["K"], v["H"], W); return W
def sim(W, cost=COST, delist=0.0, o=op, c=cl):
    r, e, tv = np.zeros(T), np.zeros(T), np.zeros(T); L.sim(T, N, o, c, last, np.ascontiguousarray(cost), W, delist, r, e, tv); return r, e, tv
def stats(r, d=dates):
    q = np.cumprod(1 + r); s = pd.Series(r, d); y = ((1 + s).groupby(d.year).prod() - 1) * 100
    return dict(cagr=round((q[-1] ** (365 / len(r)) - 1) * 100, 1), sh=round(r.mean() / r.std() * 365 ** .5, 2),
                dd=round((1 - q / np.maximum.accumulate(np.r_[1, q])[1:]).max() * 100, 1), yr={int(k): round(v, 1) for k, v in y.items()})
def self_check():
    """one coin held throughout must equal its own price path, and a target known late must not earn earlier"""
    W = np.zeros((T, N)); W[200:, btc] = 1; r = sim(W, COST * 0)[0]
    assert abs(np.prod(1 + r) - cl[-1, btc] / op[201, btc]) < 1e-6 and (r[:201] == 0).all()
def ybounds(y): return int(np.searchsorted(dates, pd.Timestamp(f"{y}-01-01"))), int(np.searchsorted(dates, pd.Timestamp(f"{y+1}-01-01")))
def chain(R, n=20, vers=VERS, cost=COST, delist=0.0, years=range(2020, 2027), key=None, drop=None):
    """each 1 January take the n best by Sharpe on all earlier days; one account with their average weights"""
    WW = np.zeros((T, N)); W = np.empty((T, N)); picks = {}
    for y in years:
        a, b = ybounds(y); x = R[:, 1:a]; sc = x.mean(1) / (x.std(1) + 1e-12) if key is None else key(x)
        p = np.argsort(-sc, kind="stable")[:n]; picks[y] = p; lo = a - 1; hi = min(b - 1, T)
        for j in p: WW[lo:hi] += weights(vers[j], W)[lo:hi] / n
    if drop is not None: WW[:, drop] = 0
    a = ybounds(years[0])[0]; r, e, tv = sim(WW, cost, delist); return r[a:], e[a:], tv[a:], picks, WW
self_check()
if __name__ == "__main__":
    t0 = time.time(); R = np.zeros((len(VERS), T), np.float32); W = np.empty((T, N)); print(T, N, len(VERS))
    for j, v in enumerate(VERS): R[j] = sim(weights(v, W))[0]
    np.savez(H / "data/grid.npz", R=R); print("grid", round(time.time() - t0), "s")
