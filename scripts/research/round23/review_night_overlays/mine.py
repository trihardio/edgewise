"""Own simulator of the US account with the Overlooked overlay: positions in dollars inside one account, never rescaled for free. Written before the lab's code was opened.
Inputs that are not this lab's: round 22 reviewer's event table with the dead companies (ev_b, paths_b, t6), portfolio lab's desk series and margin use, day half of review_nq_shares."""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import itertools, numpy as np, pandas as pd
ME = Path(__file__).resolve().parent; R23 = ME.parent; RS = R23.parent; ROOT = ME.parents[3]; W = RS / "round22/review_nasdaq_small/data"; PF = R23 / "portfolio/data"
z = np.load(W / "paths.npz"); days, IWM = z["days"].astype("datetime64[D]"), np.nan_to_num(z["IWM"]); T = len(days); DT = pd.DatetimeIndex(days); yr = DT.year.to_numpy(); LI = np.r_[0, np.cumsum(np.log1p(IWM))]
z = np.load(W / "paths_b.npz"); PL, PH = z["L"], z["has"]
b = pd.read_csv(ROOT / "data/cache/learn/fundamentals/fred-DTB3.csv"); b = pd.Series(pd.to_numeric(b.iloc[:, 1], errors="coerce").to_numpy(), pd.to_datetime(b.iloc[:, 0])).ffill(); TB = b.reindex(DT, method="ffill").shift(1).bfill().to_numpy() / 25200
n = pd.read_parquet(RS / "round21/etf_flows/data/nav.parquet"); n = n[n.s == "TWM"]; n = pd.Series(n.nav.to_numpy(), pd.to_datetime(n.d)); n = n[~n.index.duplicated()].reindex(DT).ffill(); TWM = np.nan_to_num(n.pct_change().to_numpy()); bad = np.abs(TWM + 2 * IWM) > .04; TWM[bad] = -2 * IWM[bad]
GRID = list(itertools.product((1.5e8, 3e8), (.05, .08), (.5, .7, .8), (20, 30), (21, 42, 63))); S15, A16, ZZ = np.searchsorted(yr, 2015), np.searchsorted(yr, 2016), int(np.searchsorted(days, np.datetime64("2026-12-21"), "right"))


def rank250(k, sc, y0=2014):
    out = np.full(len(k), np.nan)
    for i in range(len(k)):
        a, c = np.searchsorted(k, k[i] - 250), np.searchsorted(k, k[i])
        if c - a >= 50 and np.isfinite(sc[a:c]).sum() >= 50: q = sc[a:c]; q = q[np.isfinite(q)]; out[i] = (q < sc[i]).mean()
    return out


def myrank(t, facts, lam=10.):
    """own ridge: winsorised z-scores of price and volume facts, target = excess over IWM in 21 and 42 sessions, fitted each January on closed windows; ranked against jumps of the 250 sessions before with that January's weights"""
    X = t[facts].to_numpy(float); Y = np.clip(t[["x21", "x42"]].to_numpy(float), -.9, 1.5); k = t.k.to_numpy(); out = np.full(len(t), np.nan)
    for y in range(2014, 2027):
        s0 = np.searchsorted(yr, y); tr = (t.e1.to_numpy() + 43 < s0) & np.isfinite(Y).all(1); te = np.flatnonzero((yr[k] >= y - 1) & (yr[k] <= y)); lo, md, hi = np.nanpercentile(X[tr], [2, 50, 98], 0); f = lambda A: np.clip(np.where(np.isfinite(A), A, md), lo, hi); m, s = f(X[tr]).mean(0), f(X[tr]).std(0) + 1e-9
        B = (f(X[tr]) - m) / s; v = Y[tr].mean(1); q = pd.Series(v).groupby(yr[k[tr]]).transform("mean").to_numpy(); w = np.linalg.solve(B.T @ B + lam * np.eye(B.shape[1]), B.T @ (v - q)); r = rank250(k[te], (f(X[te]) - m) / s @ w); g = yr[k[te]] == y; out[te[g]] = r[g]
    return out


def sel(t, sc, v): return ((t.cap < v[0]) & (t.jump > np.log(1 + v[1])) & (sc > v[2])).to_numpy()


def side(t, i, order, cost, auc):
    """cost of one side: quarter of the half-spread + 5 bps in the auction when the order is under a quarter of the usual closing auction (6.9% of daily money), else the whole half-spread"""
    if auc is None: return cost * (t["s_"][i] + .0005)
    dv = t["dv_"][i]; f = .25 if np.isfinite(dv) and order <= auc * .069 * dv else 1.; return cost * (f * t["s_"][i] + .0005)


def arr(t):
    d = {c + "_": t[c].to_numpy() for c in ("k", "row", "e1", "j", "last", "unex", "s")}; d["dv_"] = np.where(t.kind == "sec", np.nan, t.dv20); return d


def standalone(d, pick, sc, slots, hold, cost=1., auc=.25, order=300., a0=S15, z0=None):
    """one version in its own purse: daily return with bills on idle cash (plain), invested share"""
    z0 = z0 or ZZ; s = np.flatnonzero(pick & (d["e1_"] >= a0)); s = s[np.lexsort((-np.nan_to_num(sc[s]), d["e1_"][s]))]; en = d["e1_"][s]; cash, pos, eq, p = 1., {}, 1., 0; ret, inv = np.zeros(T), np.zeros(T)
    for t in range(a0, z0):
        cash *= 1 + TB[t]; val = 0.
        for j in list(pos):
            i, v0, a, c = pos[j]; r, o = d["row_"][i], t - d["k_"][i]; o = min(o, 79); v = v0 * np.exp(PL[r, o] - PL[r, a - d["k_"][i]])
            if t > d["last_"][i]: cash += v * (.5 if d["unex_"][i] else 1.) * (1 - c); del pos[j]
            elif t >= a + hold and (PH[r, o] or t >= a + hold + 10): cash += v * (1 - c); del pos[j]
            else: val += v
        while p < len(s) and en[p] == t:
            i = s[p]; p += 1
            if d["j_"][i] in pos or len(pos) >= slots: continue
            x = min((cash + val) / slots, cash)
            if x <= 0: continue
            c = side(d, i, order, cost, auc); cash -= x; pos[d["j_"][i]] = (i, x * (1 - c), t, c); val += x * (1 - c)
        e = cash + val; ret[t] = e / eq - 1; eq = e; inv[t] = val / e
    return ret, inv


def choose(P, top=5):
    """each January the five versions with the best Sharpe from 2015 to the December before"""
    o = {}
    for y in range(2016, 2027): q = P[:, S15:np.searchsorted(yr, y)]; o[y] = np.argsort(-q.mean(1) / (q.std(1) + 1e-12))[:top]
    return o


def st(r):
    v = np.cumprod(1 + r); return round(100 * (v[-1] ** (252 / len(r)) - 1), 1), round(r.mean() / r.std() * 252 ** .5, 2), round(100 * (1 - v / np.maximum.accumulate(np.r_[1, v])[1:]).max(), 1)
def yrs(r): return " ".join(f"{100 * (np.prod(1 + r[yr[A16:ZZ] == y]) - 1):.0f}" for y in range(2016, 2027))
