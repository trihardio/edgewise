"""The Flow Book hour by hour, and what it earns after each event. flow.py map [design|sealed]"""
import sys
import numpy as np
import pandas as pd
import events as V
import panel as PN
H = V.H
ROLL = 24


def hourly(M, mode):
    """Hourly gross P&L, funding and trading cost of the frozen book (weights set at 00:00 open, held to the next)."""
    B, W = PN.book(mode)
    full = B.pnl(W)
    w = W[M.cols].to_numpy(); nd = M.n // 24
    o = M.o[: nd * 24].copy(); c = M.c[: nd * 24]
    o = np.where(np.isfinite(o), o, pd.DataFrame(c).ffill(limit=48).to_numpy())
    nx = np.vstack([o[1:], c[-1:]])
    d0 = np.repeat(o[::24], 24, 0)
    x = np.nan_to_num((nx - o) / d0)                                          # move of hour i against the day's open price
    g = (np.repeat(w[:nd], 24, 0) * x)
    dW = W.diff().abs().fillna(W.abs())
    cost = (dW * B.side).sum(axis=1).to_numpy()[:nd]
    f = (W * (B.net - B.ret.fillna(0))).sum(axis=1).to_numpy()[:nd]
    pnl = g.sum(1)
    pnl[::24] -= cost
    for s in (7, 15, 23): pnl[s::24] += f / 3
    side = B.side[M.cols].to_numpy()
    h = pd.DataFrame({"pnl": pnl, "gross": np.repeat(np.abs(w[:nd]).sum(1), 24), "side": np.repeat((np.abs(w[:nd]) * side).sum(1), 24)}, M.idx[: nd * 24])
    return h, full, g, w, side


def fwd(x, k):
    """Sum of x over the k hours that start one hour after i closed."""
    c = np.r_[0, np.cumsum(x)]; n = len(x); i = np.arange(n)
    return c[np.minimum(i + 1 + k, n)] - c[np.minimum(i + 1, n)]


def shift_luck(y, ev, lo, hi, rng, n=2000):
    """Mean of y over the event list moved by one random offset inside [lo, hi): keeps the spacing."""
    L = hi - lo; e = ev - lo
    return np.array([np.nanmean(y[lo + (e + s) % L]) for s in rng.integers(48, L - 48, n)])


if __name__ == "__main__":
    mode = sys.argv[2] if len(sys.argv) > 2 else "design"
    M = V.Mkt(mode)
    h, full, *_ = hourly(M, mode)
    d = h.pnl.groupby(h.index.floor("D")).sum()
    a, b = d["2020-09":], full.reindex(d.index)["2020-09":]
    print(f"hourly against frozen daily P&L: corr {np.corrcoef(a, b)[0, 1]:.4f}, a year {a.mean()*36500:.1f}% against {b.mean()*36500:.1f}%")
    h.to_parquet(H / f"cache/flow_{mode}.parquet")
    E = V.market(M); rng = np.random.default_rng(18)
    lo, hi = M.idx.searchsorted(pd.Timestamp("2020-09-01", tz="UTC")), len(h) - 168
    q = M.idx.quarter.to_numpy() % 2 == 1; rows = []
    for k in (24, 72, 168):
        y = fwd(h.pnl.to_numpy(), k) * 100; base = np.nanmean(y[lo:hi])
        for nm, ev in E.items():
            ev = ev[(ev >= lo) & (ev < hi)]
            if len(ev) < 10: continue
            v = y[ev]; L = shift_luck(y, ev, lo, hi, rng)
            rows.append((nm, k, len(ev), v.mean(), base, v.mean() - base, (v > 0).mean() * 100, v.std() / len(v) ** .5, (L <= v.mean()).mean() * 100,
                         v[q[ev]].mean() - base, v[~q[ev]].mean() - base, v.min()))
    r = pd.DataFrame(rows, columns="event hours n book_after usual diff up% se luck_pct odd_diff even_diff worst".split())
    r.to_csv(H / f"out/map_flow_{mode}.csv", index=False)
    print(r.round(2).to_string(index=False))
