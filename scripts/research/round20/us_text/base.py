"""Shared loader for us_text: round 19's survivor-free US panel, facts known the evening before, achievable fills and forward returns for any list of (company, session).
Session k is the first session whose open comes after the news. Yahoo names fill at the open of k, SEC-priced (mostly dead) names at the first printed close within 3 sessions."""
import sys
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1] / "round19/us_factory"))
import duckdb, numpy as np, pandas as pd
import lib
from lib import days, ciks, LAST, SRC, END, R, P, O, DV, T, N, yr, etf, D as F
W = H / "data"; YS = np.load(F / "meta.npz")["YS"]
MC, DV20 = (np.load(F / f"{k}.npy", mmap_mode="r") for k in ("MC", "DV20"))
HS = (1, 2, 3, 5, 10, 21, 42, 63, 126)
def _cum(name, loss):
    """cumulative log return, T+1 rows: C[k+1]-C[k] is day k's return. An unexplained last print books `loss` the day after"""
    f = W / f"{name}.npy"
    if not f.exists():
        X = np.lib.format.open_memmap(W / f"{name}.tmp.npy", "w+", "f4", (T + 1, N), fortran_order=True)
        bad = (END == 2) & (LAST < T - 1)
        for a in range(0, N, 500):
            r = np.array(R[:, a:a + 500], "f8")
            for i in range(r.shape[1]):
                j = a + i; r[LAST[j] + 1:, i] = 0
                if bad[j]: r[LAST[j] + 1, i] = loss
            X[0, a:a + 500] = 0; X[1:, a:a + 500] = np.cumsum(np.log1p(np.clip(r, -.99, None)), 0)
        X.flush(); del X; (W / f"{name}.tmp.npy").rename(f)
    return np.load(f, mmap_mode="r")
CL = _cum("CL", -.5); CS = _cum("CS", 0.)   # for a long: -50% after an unexplained end; for a short: nothing gained
def bench():
    """log cumulative IWM and SPY, and equal-weight daily return of all $3+ stocks in four size groups (cap known the evening before)"""
    f = W / "bench.npz"
    if not f.exists():
        num = np.zeros((T, 4)); den = np.zeros((T, 4))
        for a in range(0, N, 500):
            r = np.clip(np.array(R[:, a:a + 500]), -.95, 3); p = pd.DataFrame(np.array(P[:, a:a + 500])).ffill(limit=5).shift(1).values; m = pd.DataFrame(np.array(MC[:, a:a + 500])).ffill(limit=5).shift(1).values
            ok = (p >= 3) & np.isfinite(m) & (np.arange(T)[:, None] <= LAST[a:a + 500]); g = np.digitize(np.nan_to_num(m), [1e8, 5e8, 2e9])
            for q in range(4): s = ok & (g == q); num[:, q] += np.where(s, r, 0).sum(1); den[:, q] += s.sum(1)
        np.savez(f, G=num / np.maximum(den, 1), n=den, IWM=etf("IWM"), SPY=etf("SPY"))
    z = np.load(f); return {k: z[k] for k in z.files}
B = bench(); CI, CP = (np.r_[0, np.cumsum(np.log1p(B[k]))] for k in ("IWM", "SPY")); CG = np.vstack([np.zeros(4), np.cumsum(np.log1p(B["G"]), 0)])
JX = {c: i for i, c in enumerate(ciks)}
def next_session(ts):
    """index of the first session whose 9:30 New York open is after the UTC time"""
    t = pd.to_datetime(ts, utc=True).dt.tz_convert("America/New_York"); d = t.dt.tz_localize(None).values.astype("datetime64[D]"); late = (t.dt.hour * 60 + t.dt.minute).values >= 9 * 60 + 25
    return np.where(late, np.searchsorted(days, d, side="right"), np.searchsorted(days, d, side="left"))
def after_date(d):
    """only a filing date is known: first session strictly after that date (safe: EDGAR moves anything after 17:30 to the next day)"""
    return np.searchsorted(days, pd.to_datetime(d).values.astype("datetime64[D]"), side="right")
def features(e, hs=HS):
    """e has j (column) and k (session). Adds facts of session k-1, the fill, and returns from the fill: l{h} long, s{h} for a short, minus IWM (x), minus own size group (g)"""
    e = e[(e.k > 25) & (e.k < T) & (e.j >= 0)].copy(); e = e[e.k.values <= LAST[e.j.values]]; e = e.sort_values(["j", "k"]).reset_index(drop=True); n = len(e); J, K = e.j.values, e.k.values
    o = {c: np.full(n, np.nan, "f4") for c in ["p", "mc", "dv20", "sd60", "m5", "m21", "m126", "m252", "gap", "day0", "hi52"] + [f"{a}{h}" for a in ("l", "s") for h in hs]}; ent = np.full(n, -1); isop = np.zeros(n, bool)
    b = np.flatnonzero(np.r_[True, J[1:] != J[:-1], True]) if n else np.array([0])
    for a, z in zip(b[:-1], b[1:]):
        j = J[a]; pp = np.array(P[:, j]); pf = pd.Series(pp).ffill(limit=10).values; c = np.array(CL[:, j], "f8"); cs = np.array(CS[:, j], "f8"); r = np.array(R[:, j]); op = np.array(O[:, j]); dv = np.array(DV[:, j]); m = np.array(MC[:, j]); d2 = np.array(DV20[:, j]); L = LAST[j]; yh = SRC[j] == 1
        for i in range(a, z):
            k = K[i]; q = k - 1; o["p"][i] = pf[q]; o["mc"][i] = m[q]; o["dv20"][i] = d2[q]; x = r[max(0, k - 60):k]; x = x[x != 0]; o["sd60"][i] = x.std() if len(x) > 20 else np.nan
            for nm, h in (("m5", 5), ("m21", 21), ("m126", 126), ("m252", 252)): o[nm][i] = c[k] - c[k - h] if k >= h and np.isfinite(pp[max(0, k - h - 10):k - h + 1]).any() else np.nan
            w = c[max(0, k - 252):k + 1]; o["hi52"][i] = c[k] - w.max()
            if yh and np.isfinite(op[k]) and .3 < op[k] < 3 and dv[k] > 0: ent[i] = k; isop[i] = True; e0 = c[k + 1] + np.log(op[k]); es = cs[k + 1] + np.log(op[k]); o["gap"][i] = e0 - c[k]
            else:
                u = np.flatnonzero(np.isfinite(pp[k:min(k + 4, L + 1)]))
                if not len(u): continue
                ent[i] = k + u[0]; e0 = c[ent[i] + 1]; es = cs[ent[i] + 1]; o["gap"][i] = e0 - c[k]
            o["day0"][i] = c[k + 1] - c[k]
            for h in hs:
                x = ent[i] + h
                if x <= T: o[f"l{h}"][i] = c[x] - e0; o[f"s{h}"][i] = cs[x] - es
    for k_, v in o.items(): e[k_] = v
    e["ent"], e["isopen"] = ent, isop; e = e[e.ent >= 0].reset_index(drop=True); g = np.digitize(e.mc.fillna(0), [1e8, 5e8, 2e9]); e["g"] = np.where(e.mc.notna(), g, -1); e["y"] = yr[e.k]; io = np.where(e.isopen, 0, 1)
    for h in hs:   # hold h sessions: out at the close of ent+h-1; IWM and the group end with the stock's last print
        x = np.minimum(np.minimum(e.ent.values + h, T), LAST[e.j.values] + 1); s = np.minimum(e.ent.values + io, x); e[f"x{h}"] = np.expm1(e[f"l{h}"]) - np.expm1(CI[x] - CI[s]); e[f"g{h}"] = np.expm1(e[f"l{h}"]) - np.where(g >= 0, np.expm1(CG[x, g] - CG[s, g]), np.nan)
    return e.drop(columns=[f"l{h}" for h in hs]).copy()
def tstat(x, day):
    """mean and t by independent entry days"""
    x = np.asarray(x, float); ok = np.isfinite(x); x = np.clip(x[ok], -1, 3); d = np.asarray(day)[ok]
    if len(x) < 10: return np.nan, np.nan, 0, 0
    s = pd.Series(x - x.mean()).groupby(d).sum(); return x.mean(), x.mean() / (np.sqrt((s ** 2).sum()) / len(x)), len(x), len(s)
