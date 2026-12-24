"""The yearly blind choice, 16 books. fact_t(): daily (best fifth - worst fifth of 7-day return after funding)/2 per fact; scores(): 16 scores a day; run(): the account."""
import json, os
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; D = H / "data"
z = np.load(D / "panel.npz"); days = pd.DatetimeIndex(z["days"]); co = pd.read_parquet(D / "coins.parquet"); S = np.array(co.sym); yr = days.year.to_numpy()
q = np.load(D / "slice.npz"); U, um = q["U"], np.maximum(q["um"], .05); F = json.load(open(D / "facts.json")); fam = np.array([f[1] for f in F]); names = [f[0] for f in F]
RK = np.load(D / "ranks.npy", mmap_mode="r"); w = np.load(D / os.environ.get("FWD", "fwd.npz")); w = {k: w[k] for k in w.files}
START = np.flatnonzero(days == "2020-07-01")[0]; I0 = np.flatnonzero(days == "2021-12-31")[0]; I1 = np.flatnonzero(days == "2026-12-19")[0]
import pickle
_c = pd.read_csv(H.parents[1] / "round20/statarb/data/coins.csv"); cls = dict(zip(_c[_c.exchange == "binance"].symbol, _c[_c.exchange == "binance"].cls))
MAJ = {"BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"}
cost = np.array([.0005 + (.0002 if s in MAJ else .01 if cls.get(s) == "meme" else .001) for s in S])
G = pickle.load(open(H.parents[1] / "round21/review_vetoes/data/flags.pkl", "rb")); gd = pd.date_range("2022-10-01", periods=len(G["B"]))
def _f(a): 
    a = a if isinstance(a, pd.DataFrame) else pd.DataFrame(a); C_ = [str(c) for c in np.load(H.parents[1] / "round20/review_insider_crypto/data/panel.npz", allow_pickle=True)["coins"]]
    a = pd.DataFrame(np.asarray(a), gd, C_); return a.reindex(index=days, columns=S)
bor = _f(G["B"]); BAN = ((bor > 1).astype(float).rolling(3, min_periods=1).max() > 0).to_numpy() | ((_f(G["A30"]) > .05).to_numpy() & (_f(G["known"]).fillna(0).to_numpy() > 0))
def nw(x, L=7):
    x = x[np.isfinite(x)]; n = len(x)
    if n < 60: return 0.
    e = x - x.mean(); v = e @ e / n + 2 * sum((1 - k / (L + 1)) * (e[k:] @ e[:-k]) / n for k in range(1, L + 1)); return float(x.mean() / np.sqrt(v / n))
def spread(rank, y):  # best fifth minus worst fifth, halved, a day
    out = np.full(len(days), np.nan)
    for i in range(START, len(days)):
        ok = np.isfinite(y[i]) & (rank[i] != 0) & U[i]; n = ok.sum()
        if n < 25: continue
        r = rank[i][ok]; k = max(1, n // 5); o = np.argsort(r, kind="stable"); v = y[i][ok]; out[i] = (v[o[-k:]].mean() - v[o[:k]].mean()) / 2
    return out
def crank(x):  # centred percentile rank inside the slice
    a = pd.DataFrame(np.where(U, x, np.nan)); n = a.notna().sum(axis=1); return ((a.rank(axis=1).sub(1)).div((n - 1).clip(lower=1), axis=0) - .5).fillna(0).to_numpy("float32")
def upto(y): return np.flatnonzero(days < pd.Timestamp(f"{y}-01-01") - pd.Timedelta(days=9))[-1] + 1
WAYS = [("t1.5",), ("t2",), ("n5",), ("n8",), ("n12",), ("f.5",), ("f1",), ("f1.5",)]
def scores(DS, y0=2022, y1=2026, log=None):
    """DS (fact, day) spreads. Returns 16 arrays day x coin (nan outside slice)."""
    Z = np.zeros((16,) + U.shape, "float32"); Y = w["X"] - w["FU"]
    famN = list(dict.fromkeys(fam))
    for y in range(y0, y1 + 1):
        u = upto(y); t = np.array([nw(d[START:u]) for d in DS]); sel = (days >= pd.Timestamp(f"{y}-01-01") - pd.Timedelta(days=22)) & (days < f"{y + 1}-01-01"); sel_i = np.flatnonzero(sel); hist = np.arange(START, sel_i[-1] + 1)
        if log is not None: log[y] = {n: round(v, 2) for n, v in zip(names, t)}
        for b, (way,) in enumerate(WAYS):
            if way[0] == "t" or way[0] == "n":
                ch = np.flatnonzero(np.abs(t) > float(way[1:])) if way[0] == "t" else np.argsort(-np.abs(t))[: int(way[1:])]
                s = sum((np.sign(t[k]) * RK[k][sel_i].astype("float32") for k in ch), np.zeros((len(sel_i), U.shape[1]), "float32"))
            else:
                th = float(way[1:]); s = np.zeros((len(sel_i), U.shape[1]), "float32")
                for g in famN:
                    ch = [k for k in np.flatnonzero(fam == g) if abs(t[k]) > th]
                    if not ch: continue
                    v = np.zeros((len(hist), U.shape[1]), "float32")
                    for k in ch: v += np.sign(t[k]) * RK[k][hist].astype("float32")
                    full = np.zeros(U.shape, "float32"); full[hist] = v; full[~U] = np.nan; fr = crank(full)
                    if nw(spread(fr, Y)[START:u]) > th: s += fr[sel_i]
            full = np.full(U.shape, np.nan, "float32"); full[sel_i] = s; full[~U] = np.nan; cr = crank(full); m14 = pd.DataFrame(np.where(U, cr, np.nan)).rolling(14, min_periods=1).mean().fillna(0).to_numpy("float32")
            ys = yr == y; prev = days == pd.Timestamp(f"{y - 1}-12-31"); ys |= prev
            Z[b][ys] = cr[ys]; Z[b + 8][ys] = (cr + m14)[ys]
    return Z
def picks(Z, i, n=10, ban=True):
    ok = U[i] & np.isfinite(um[i]) & (w["LK"][i] >= 0); j = np.flatnonzero(ok); s = Z[i][j]
    if np.ptp(s) == 0 or len(j) < 2 * n: return np.array([], int), np.array([], int)
    o = j[np.argsort(-s, kind="stable")]; lo = [k for k in o if not (ban and BAN[i, k])][:n]; sh = o[::-1][:n]; return np.array(lo), np.array(sh)
def run(Z, i0=None, i1=None, mult=1., n=10, ban=True, side="LS", trades=False, drop=None, lev=1., pick=None, net=False):
    """Daily return 04:00 to 04:00, labelled by the UTC day of the start. Tranche = 1/7 of the account at entry; units held; exits, funding and both costs charged."""
    i0 = I0 if i0 is None else i0; i1 = I1 if i1 is None else i1; E = 1.; book = []; out = []; T = []; XT = {}
    for i in range(i0, i1 + 1):
        lo, sh = pick(i) if pick else picks(Z, i, n, ban)
        if drop is not None: lo, sh = [np.array([k for k in a if k not in drop], int) for a in (lo, sh)]
        for a, k, sg in ((lo, "L", 1), (sh, "S", -1)):
            if len(a) == 0 or k not in side: continue
            wt = 1 / um[i, a]; wt = lev * .5 * wt / wt.sum() * E / 7; p = w[k][i, a].astype("float64").copy(); c = cost[a] * mult; p[:, 0] -= c; p[np.arange(len(a)), w[k + "D"][i, a]] -= c * w[k + "X"][i, a]; book.append((i, wt @ p))
            if net:  # added after reading the lab: a time exit and a new entry of the same coin and side at the same 04:00 cancel
                old = XT.get((i - 7, k), {}); book.append((i, np.r_[sum(2 * cost[j] * mult * min(v, old.get(j, 0.)) for j, v in zip(a, wt)), np.zeros(6)]))
                XT[i, k] = {j: v * x for j, v, x, kd in zip(a, wt, w[k + "X"][i, a], w[k + "K"][i, a]) if kd == 0}
            if trades: T += [(i, S[j], sg, v / E, float(x), int(kd)) for j, v, x, kd in zip(a, wt, p.sum(1), w[k + "K"][i, a])]
        pnl = sum(p[i - e] for e, p in book if 0 <= i - e < 7); book = [(e, p) for e, p in book if i - e < 6]; out.append(pnl / E); E += pnl
    r = pd.Series(out, days[i0:i1 + 1] + pd.Timedelta("1D")); return (r, pd.DataFrame(T, columns="i sym side wt ret kind".split())) if trades else r
def st(r):
    e = (1 + r).cumprod(); return dict(cagr=round(100 * (e.iloc[-1] ** (365 / len(r)) - 1), 1), sharpe=round(float(r.mean() / r.std() * 365 ** .5), 2), dd=round(float(100 * (1 - e / e.cummax().clip(lower=1)).max()), 1), **{str(y): round(100 * float((1 + g).prod() - 1), 1) for y, g in r.groupby(r.index.year)})
