"""Trend State Book rebuilt from its description: features, candidates, 144 versions, January choice of five."""
import ctypes, itertools, pathlib, sys
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).parent; lib = ctypes.CDLL(str(ME / "data/sim.so"))
VERS = list(itertools.product(("mom", "calm", "sum"), (7, 10, 15), (0, 1), (0, 1), (0, 1, 2, 3)))  # rank, slots, vol size, gate, exit
XP = {0: (60, 3.), 1: (126, 4.), 2: (250, 5.), 3: (250, 0.)}

def load(src):
    z = np.load(ME / f"data/{src}.npz"); return {k: z[k] for k in z.files}

def roll(x, n, f="mean", mp=None): return getattr(pd.DataFrame(x).rolling(n, min_periods=mp or n), f)().to_numpy(np.float32)

def features(D, floor=1e9, price=60, state=True, breadth=.5, up=.25):
    C, RC, tr = D["C"], D["RC"], D["tr"]; T, N = C.shape; F = {}
    pc = np.vstack([C[:1], C[:-1]]); TR = np.fmax(D["H"] - D["L"], np.fmax(abs(D["H"] - pc), abs(D["L"] - pc)))
    F["atr"], F["atr22"], F["hh"] = roll(TR, 14), roll(TR, 22), roll(D["H"], 22, "max")
    s50, F["s100"], F["s200"] = roll(C, 50), roll(C, 100), roll(C, 200); F["V20"] = roll(D["val"], 20)
    liq = (F["V20"] >= floor) & (RC >= price) & (roll(tr.astype(np.float32), 20) >= .9 - 1e-6) & D["listed"]
    ok50 = liq & np.isfinite(s50); br = (ok50 & (C > s50)).sum(1) / np.maximum(ok50.sum(1), 1); F["br"] = br
    ret252 = np.full_like(C, np.nan); ret252[252:] = C[252:] / C[:-252] - 1
    cand = liq & tr
    if state: cand &= (C > s50) & (s50 > F["s200"]) & (ret252 > up)
    if breadth: cand &= (br > breadth)[:, None]
    r = np.zeros_like(C); r[1:] = C[1:] / C[:-1] - 1; ix = D["ix"]; m = np.zeros(T, np.float32); m[1:] = ix[1:] / ix[:-1] - 1
    mm = pd.Series(m); var = lambda n: (mm ** 2).rolling(n).mean().to_numpy() - mm.rolling(n).mean().to_numpy() ** 2
    cov = roll(r * m[:, None], 250) - roll(r, 250) * mm.rolling(250).mean().to_numpy()[:, None]; b = cov / var(250)[:, None]
    lag = lambda x: np.vstack([np.full((10, N), np.nan, np.float32), x[:-10]])
    rs = lag(roll(r, 240, "sum")) - b * lag(np.repeat(mm.rolling(240).sum().to_numpy(np.float32)[:, None], N, 1))
    r120, m120 = roll(r, 120), mm.rolling(120).mean().to_numpy()[:, None]
    v = (roll(r * r, 120) - r120 ** 2) - 2 * b * (roll(r * m[:, None], 120) - r120 * m120) + b * b * var(120)[:, None]
    mom = rs / np.sqrt(np.maximum(v, 1e-9)); calm = -F["atr"] / C
    good = cand & np.isfinite(mom) & np.isfinite(calm)
    F["mom"], F["calm"] = (np.where(good, x, np.nan).astype(np.float32) for x in (mom, calm))
    pr = lambda x: pd.DataFrame(x).rank(axis=1, pct=True).to_numpy(np.float32); F["sum"] = pr(F["mom"]) + pr(F["calm"])
    F["gate"] = (ix > pd.Series(ix).rolling(200).mean().to_numpy()).astype(np.uint8); F["cand"] = good
    return F

def run(D, F, ver, t1, cm=1., eq0=1e8, pc=0., dead=.9, delay=0, impact=0., acct=0., score=None):
    rank, K, vs, g, xm = ver; T, N = D["C"].shape; cap, ck = XP[xm]
    par = np.array([K, vs, g, xm, cap, ck, cm, eq0, pc, dead, delay, impact, acct], float); eq, ex, tr = np.zeros(T), np.zeros(T), np.zeros((20000, 5))
    day = D["days"].astype("datetime64[D]").astype(np.int32); p = lambda a, t: np.ascontiguousarray(a, t).ctypes.data_as(ctypes.c_void_p)
    keep = [np.ascontiguousarray(a, np.float32) for a in (D["O"], D["H"], D["L"], D["C"], D["RC"], F["V20"])]
    k2 = [np.ascontiguousarray(a, np.uint8) for a in (D["tr"], D["listed"])]
    k3 = [np.ascontiguousarray(a, np.float32) for a in (F["atr"], F["atr22"], F["hh"], F["s100"], F["s200"], F[rank] if score is None else score)]
    q = lambda a: a.ctypes.data_as(ctypes.c_void_p)
    n = lib.sim(T, N, *map(q, keep), *map(q, k2), *map(q, k3), q(F["gate"]), q(day), q(par), int(t1), q(eq), q(ex), q(tr), len(tr))
    return eq, ex, tr[:n]

def grid(D, F, start="2003-01-01", **kw):
    days = pd.DatetimeIndex(D["days"]); t1 = days.searchsorted(pd.Timestamp(start)); R = {}
    for v in VERS:
        eq, _, _ = run(D, F, v, t1, **kw); R[v] = pd.Series(eq, days).pct_change().iloc[t1:].fillna(0)
    return pd.DataFrame(R)

def sharpe(x): return x.mean() / x.std() * 252 ** .5

def chain(R, first=2008, n=5):
    out, picks = [], {}
    for y in range(first, R.index[-1].year + 1):
        past = R[R.index.year < y]; s = (past.mean() / past.std()).replace([np.inf, -np.inf], np.nan).dropna()
        p = s.sort_values(ascending=False).index[:n]; picks[y] = list(p); w = (1 + R.loc[R.index.year == y, list(p)]).cumprod().mean(axis=1)
        out.append(w / w.shift(1).fillna(1) - 1)
    return pd.concat(out), picks

def stats(x, name=""):
    e = (1 + x).cumprod(); cg = e.iloc[-1] ** (252 / len(x)) - 1; dd = (e / e.cummax().clip(lower=1) - 1).min()
    yr = ((1 + x).groupby(x.index.year).prod() - 1) * 100; best = yr.idxmax(); wo = x[x.index.year != best]
    print(f"{name:34s} CAGR {cg*100:5.1f} Sh {sharpe(x):4.2f} DD {dd*100:5.1f} exBest({best}) {((1+wo).prod()**(252/len(wo))-1)*100:5.1f} | " + " ".join(f"{y%100:02d}:{v:.0f}" for y, v in yr.items()), flush=True)
