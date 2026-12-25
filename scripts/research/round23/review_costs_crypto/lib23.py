"""Reviewer's own account and gap rule, from the claim text. Prices, funding, members and lean targets: the round 22 reviewer's panel (raw files), not the lab's.
Row t: signal closed at t 00:00, trade at t 04:00 UTC, return to t+1 04:00."""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np, pandas as pd
ME = Path(__file__).resolve().parent; RS = ME.parents[1]
import importlib.util
sp = importlib.util.spec_from_file_location("lib22", RS / "round22/review_coin_books_2/lib.py"); L = importlib.util.module_from_spec(sp); sp.loader.exec_module(L)
days, C, n, k, R1, CAN, F, COST = L.days, L.C, L.n, L.k, L.R1, L.CAN, L.F, L.COST
MEME = COST > .009; CLOW = np.where(MEME, .0015, COST)
past = pd.DataFrame(np.where(CAN, R1, np.nan)).shift(1)                       # returns that ended at this row's trade
SW = past.rolling(30, min_periods=10).std().clip(.02, .30).fillna(.06).to_numpy()
W0 = np.load(RS / "round22/review_coin_books_2/data/w.npz"); bad = W0["bad"]; ban = L.ban
SIZES = (.02, .03, .04, .05, .07, .10, .13, .15, .17); HYP = SIZES

def gaps(W, x, cost, sw=SW):
    a = np.abs(W); m = a.sum(1) / np.maximum((a > 0).sum(1), 1); s = np.maximum(a, .5 * m[:, None]); return x * (cost * s ** 2 / sw ** 2) ** (1 / 3)

def acct(W, mode="exact", x=0., cost=COST, gcost=None, start=None, end=None, edge=True, r=R1, can=CAN, f=F, detail=False):
    """exact: to target every day. gap: the claim's rule. band: to target when further than x (times cost/0.15%). edge=False: the gap rule, but trades all the way to target."""
    W = W.astype(float); g = gaps(W, x, cost if gcost is None else gcost) if mode == "gap" else np.broadcast_to(x * (cost if gcost is None else gcost) / .0015, W.shape) if mode == "band" else np.full(W.shape, x if mode == "flat" else 0.)
    on = np.flatnonzero(np.abs(W).sum(1) > 0); s0 = on[0] if start is None else max(on[0], days.get_loc(pd.Timestamp(start))); s1 = n - 1 if end is None else days.get_loc(pd.Timestamp(end)) + 1
    h = np.zeros(k); ret, cst, trn = np.zeros(n), np.zeros(n), np.zeros(n); P = np.zeros((n, k)) if detail else None; H = np.zeros((n, k)) if detail else None
    for t in range(s0, s1):
        d = W[t] - h; go = (np.abs(d) > g[t]) | ((W[t] == 0) & (h != 0)); to = np.where(W[t] == 0, 0, W[t] - (np.sign(d) * g[t] if mode == "gap" and edge else 0))
        new = np.where(go, to, h); new = np.where(can[t], new, 0.); fee = np.abs(new - h) * cost * can[t]
        p = new * r[t] - new * f[t] - fee; ret[t] = p.sum(); cst[t] = fee.sum(); trn[t] = np.abs(new - h).sum(); h = new * (1 + r[t]) / (1 + ret[t])
        if detail: P[t] = p; H[t] = new
    ix = days[s0:s1]; o = pd.DataFrame(dict(ret=ret[s0:s1], cost=cst[s0:s1], turn=trn[s0:s1]), ix); return (o, P, H) if detail else o

def S(x):
    e = (1 + x).cumprod(); return f"{100 * (e.iloc[-1] ** (365 / len(x)) - 1):5.1f} / {x.mean() / x.std() * 365 ** .5:.2f} / {100 * (1 - e / e.cummax().clip(lower=1)).max():.1f}"
Y = lambda x: {int(a): round(100 * float((1 + b).prod() - 1), 1) for a, b in x.groupby(x.index.year)}

def gain(new, old):
    """yearly points at the old form's swings, and t (Newey-West, 10 lags)"""
    i = new.index.intersection(old.index); a, b = new[i], old[i]; d = a * b.std() / a.std() - b; e = (d - d.mean()).to_numpy(); m = len(e); v = e @ e / m
    for q in range(1, 11): v += 2 * (1 - q / 11) * (e[q:] @ e[:-q]) / m
    return f"{36500 * d.mean():+.1f} (t {d.mean() / (v / m) ** .5:.1f})"
def flow():
    w = pd.read_parquet(ME / "data/flow_scaled.parquet").reindex(index=days, columns=C).fillna(0).to_numpy(float); return w
