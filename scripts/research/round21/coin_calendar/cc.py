"""Shared helpers: hourly price store of round 20 (statarb/data, 660 perps, dead ones in), event panels, one-trade-at-a-time books with costs and funding, yearly rolling choice.
Hour 0 = 2019-12-01 00:00 UTC. A trade at hour h fills at the open of the bar that starts at h, so h must be at or after the first full hour after the notice."""
import csv, re, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; D = HERE / "data"; R20 = HERE.parents[1] / "round20"; S = R20 / "statarb/data"; W = R20 / "wildcard/data"
T0 = pd.Timestamp("2019-12-01", tz="UTC"); C = pd.read_csv(S / "coins.csv"); op = np.load(S / "open.npy", mmap_mode="r"); fu = np.load(S / "fund.npy", mmap_mode="r"); qv = np.load(S / "qv.npy", mmap_mode="r")
NC, NH = op.shape; M = np.load(W / "mkt.npy"); COST = (C.fee + C.slip).values.astype(float); SYM = {s: i for i, s in enumerate(C.symbol)}; BT, ET = SYM["BTCUSDT"], SYM["ETHUSDT"]
base = {}
for i, s in enumerate(C.symbol): base.setdefault(re.sub(r"^(1000000|100000|10000|1000|1M)", "", s[:-4]), i); base.setdefault(s[:-4], i)
ND = NH // 24; day = pd.date_range(T0, periods=ND, freq="D"); YR = day.year.values
hour = lambda ts: (pd.to_datetime(ts, utc=True) - T0).total_seconds() / 3600
_m = {}
def arr(i):
    """prices forward-filled for at most 3 hours, funding, for one coin"""
    if i not in _m:
        if len(_m) > 700: _m.clear()
        o = np.asarray(op[i], np.float32); _m[i] = (o, np.nan_to_num(np.asarray(fu[i], np.float32)))
    return _m[i]
PRE = (168, 72, 24, 6); POST = (1, 6, 12, 24, 48, 72, 168)
def panel(e, pre=PRE, post=POST):
    """log move of the coin less the average coin, before and after hour h; adds columns p<k>, r<k>, f<k> (funding a long pays)"""
    e = e[(e.h > 200) & (e.h < NH - 200)].sort_values(["i", "h"]).reset_index(drop=True); X = {}
    for i, g in e.groupby("i"):
        o, f = arr(int(i)); x = np.log(o.astype(np.float64)); lx = pd.Series(x).ffill(limit=6).values - M; cf = np.cumsum(f); q = g.h.values; b0 = np.where(np.isfinite(x[q]), lx[q], np.nan)
        for k in pre: X.setdefault(f"p{k}", np.full(len(e), np.nan))[g.index] = b0 - lx[q - k]
        for k in post: X.setdefault(f"r{k}", np.full(len(e), np.nan))[g.index] = lx[q + k] - b0; X.setdefault(f"f{k}", np.full(len(e), np.nan))[g.index] = cf[q + k - 1] - cf[q - 1]
    for k, v in X.items(): e[k] = v
    e["d"] = e.h // 24; e["y"] = YR[np.minimum(e.d, ND - 1)]; return e
def line(z, tag, pre=PRE, post=POST):
    if len(z) < 8: print(f"{tag[:26]:26s} n {len(z)}"); return
    c = [f"p{k}" for k in pre] + [f"r{k}" for k in post]; g = z.groupby("d")[c].mean()
    if len(g) < 8: print(f"{tag[:26]:26s} n {len(z)} d {len(g)}"); return
    t = g.mean() / g.std() * g.notna().sum() ** .5; print(f"{tag[:26]:26s} n{len(z):5d} d{len(g):4d} " + " ".join(f"{k} {100*g[k].mean():+.1f}({t[k]:+.1f})" for k in c))
def trade(i, h, H, side, hedge="majors", mult=1., stop=None):
    """hourly profit of one trade of 1 dollar held in fixed coins, after fees, slippage, funding on both legs; None when no price was printed at h"""
    o, f = arr(int(i)); h = int(h); z = min(h + H, NH - 1)
    if h < 1 or z - h < 1 or not np.isfinite(o[h]): return None
    p = pd.Series(o[h:z + 1].astype(np.float64)).ffill().values; c = COST[int(i)] * mult; g = side * (np.diff(p) / p[0] - f[h:z] * p[:-1] / p[0]); g[0] -= c; g[-1] -= c * p[-1] / p[0]
    k = np.flatnonzero(-side * (p[1:] / p[0] - 1) > stop) if stop else []
    if hedge == "majors":
        for b in (BT, ET): x, fb = arr(b); q = x[h:z + 1].astype(np.float64); g = g - side * .5 * (np.diff(q) / q[0] - fb[h:z] * q[:-1] / q[0])
        g[0] -= .0007 * mult; g[-1] -= .0007 * mult
    if hedge == "alts": R_, F_ = alts(); g = g - side * (np.nan_to_num(R_[h:z]) - np.nan_to_num(F_[h:z])); g[0] -= .0012 * mult; g[-1] -= .0012 * mult
    if len(k): g[k[0]] -= c * p[k[0] + 1] / p[0] + (.0007 if hedge == "majors" else .0012) * mult; g[k[0] + 1:] = 0      # coin and hedge both closed at the stop hour
    return g
_alt = {}
def alts():
    if not _alt: q = np.load(W / "alt15.npz"); _alt["R"], _alt["F"] = q["R"].astype(np.float64), q["F"].astype(np.float64)
    return _alt["R"], _alt["F"]
def book(e, H, side=-1, hedge="majors", w=.2, cap=1., mult=1., late=0, stop=None):
    """daily returns; weight w a trade, scaled down when the hour already holds more than cap (scaled at the moment, as in round 20). side may be a column name"""
    x = np.zeros(NH); n = np.zeros(NH); T = []
    for r in e.itertuples():
        sd = getattr(r, side) if isinstance(side, str) else side; g = trade(r.i, r.h + late, H, sd, hedge, mult, stop)
        if g is None: continue
        h = int(r.h) + late
        k = min(w, max(0., cap - n[h]))            # room left at entry decides the size, held to the exit: no free resizing
        if k <= 0: continue
        x[h:h + len(g)] += k * g; n[h:h + len(g)] += k; T.append((h, g.sum(), k))
    return x[:ND * 24].reshape(ND, 24).sum(1), np.array(T)
def st(r):
    r = np.asarray(r); c = np.cumprod(1 + r); q = c / np.maximum.accumulate(np.r_[1., c])[1:] - 1; return dict(cagr=round(100 * (c[-1] ** (365 / len(r)) - 1), 1), sh=round(r.mean() / (r.std() + 1e-12) * 365 ** .5, 2), dd=round(-100 * q.min(), 1))
def yrs(r, y): return {int(k): round(100 * (np.prod(1 + r[y == k]) - 1), 1) for k in np.unique(y)}
def roll(A, y0, K=5, a0=0):
    """A = versions x days. Each year hold the K versions with the best Sharpe of all earlier days in equal parts."""
    A = np.asarray(A); out = []; pk = {}
    for y in range(y0, YR.max() + 1): p = A[:, a0:np.flatnonzero(YR == y)[0]]; s = p.mean(1) / (p.std(1) + 1e-9); k = np.argsort(-s)[:K]; pk[y] = k.tolist(); out.append(A[k][:, YR == y].mean(0))
    return np.concatenate(out), pk
def tline(T, tag=""):
    if len(T) < 5: print(tag, "few"); return
    d = pd.Series(T[:, 1]).groupby(T[:, 0] // 24).mean(); print(f"{tag:30s} net {100*T[:,1].mean():+.2f}% t {d.mean()/d.std()*len(d)**.5:+.1f} n {len(T)} days {len(d)} win {100*(T[:,1]>0).mean():.0f}%")
def log(idea, n, best, verdict):
    f = HERE / "trials.csv"; new = not f.exists()
    with open(f, "a", newline="", encoding="utf8") as h:
        w_ = csv.writer(h); 
        if new: w_.writerow(["idea", "versions", "best", "verdict"])
        w_.writerow([idea, n, best, verdict])
