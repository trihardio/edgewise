"""Crash Net rebuild, step 3: simulate versions from the event table; daily marked returns at 1x."""
import numpy as np, pandas as pd
from pathlib import Path
OUT = Path(__file__).parent / "data"
MS = [5, 7, 10, 14, 20]
SETS = {"5": [0], "7": [1], "10": [2], "14": [3], "5/10": [0, 2], "7/14": [1, 3], "5/7/10/14": [0, 1, 2, 3], "7/10/14/20": [1, 2, 3, 4]}
HS = [1, 4, 12, 24]; MAJ = {"BTCUSDT", "ETHUSDT"}
D0 = 18262  # 2020-01-01
ND = (pd.Timestamp("2026-12-01") - pd.Timestamp("2020-01-01")).days

def load(name="ev_0.001_0.parquet"):
    e = pd.read_parquet(OUT / name)
    e["cid"] = e.sym.astype("category").cat.codes.astype(int)
    e["slip"] = np.where(e.sym.isin(MAJ), 0.0002, 0.001)
    return e

def sim(e, st, H, top, tgt, six, mult=1.0, slip_x=None, nd=ND, trades=False, six_n=6, rest=0.0002):
    s = e[(e.mi.isin(SETS[st])) & (e.rk <= top)]
    ts = s.ts.to_numpy(); mi = s.mi.to_numpy(); cid = s.cid.to_numpy()
    p = "t" if tgt else "n"
    dx = s[f"{p}x{H}"].to_numpy(); px = s[f"{p}p{H}"].to_numpy(float); fu = s[f"{p}f{H}"].to_numpy(float)
    rs = s[f"tr{H}"].to_numpy() if tgt else np.zeros(len(s))
    end = ts + dx * 900
    busy = {}; keep = np.zeros(len(s), bool); early = np.zeros(len(s), bool)
    i = 0; N = len(s)
    while i < N:
        j = i
        while j < N and ts[j] == ts[i]: j += 1
        new = [k for k in range(i, j) if busy.get((cid[k], mi[k]), 0) <= ts[k]]
        few = six and len({cid[k] for k in new}) < six_n
        for k in new:
            keep[k] = True
            if few: early[k] = True; busy[(cid[k], mi[k])] = ts[k] + 900
            else:  # a target fill inside bar x frees the slot at the next bar
                busy[(cid[k], mi[k])] = end[k] + (900 if rs[k] else 0)
        i = j
    s = s[keep]; early = early[keep]
    lim = s.lim.to_numpy(float); X = np.where(early, s.o1, px[keep]); F = np.where(early, s.f1, fu[keep]); R = np.where(early, 0, rs[keep])
    en = np.where(early, ts[keep] + 900, end[keep])
    sl = s.slip.to_numpy() if slip_x is None else np.full(len(s), slip_x)
    w = 1 / (np.minimum(s.n, top) * len(SETS[st])).to_numpy(float)
    ci = rest * mult; co = np.where(R == 1, rest * mult, (0.0005 + sl) * mult)
    tot = X / lim - 1 - ci - co * X / lim - F
    d1 = ts[keep] // 86400; d2 = en // 86400
    cross = (d2 > d1) & (en % 86400 > 0) & s.pmid.notna().to_numpy()
    a = np.where(cross, s.pmid / lim - 1 - ci, tot); b = np.where(cross, tot - a, 0)
    r = np.bincount(d1 - D0, w * a, nd + 3) + np.bincount(np.minimum(d2 - D0, nd + 2), w * b, nd + 3)
    r = r[:nd]
    if trades:
        t = s[["sym", "ex", "ts", "mi", "rk", "qv", "lim", "low", "ref", "v"]].copy(); t["ret"] = tot; t["w"] = w; t["end"] = en; t["rs"] = R; t["X"] = X
        return r, t
    return r

def stats(r, yrs=365.0):
    r = np.asarray(r, float); eq = np.cumprod(1 + r)
    return dict(cagr=100 * (eq[-1] ** (yrs / len(r)) - 1), sh=r.mean() / r.std() * np.sqrt(yrs) if r.std() else 0, dd=100 * (1 - eq / np.maximum(np.maximum.accumulate(eq), 1)).max())
idx = pd.date_range("2020-01-01", periods=ND)
def years(r, ix=idx): return {int(y): round(100 * (np.prod(1 + g) - 1), 1) for y, g in pd.Series(r, index=ix).groupby(ix.year)}
