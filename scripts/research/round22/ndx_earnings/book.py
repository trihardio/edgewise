"""Book simulator for short (or long) entries at the next open with fixed share counts: nothing is resized for free.
sim(cand, ...) : cand = list per session t of (score, q) known at the close of t; filled at the open of t+1; closed at the close of session t+H, or at the close after a squeeze stop.
Hedge: QQQ (total return) of beta x notional, opened and closed with the position; the hedge is netted, 5 bps a side on its net change. Stock 5 bps a side (cost), borrow a year (bor) on the short."""
from lab import *
RR = np.clip(np.array(R), -.95, 3); RR[~np.isfinite(RR)] = 0; OO = np.array(O); OO[~(OO > .3) | (OO > 3)] = np.nan; BE = np.nan_to_num(np.array(np.load(D / "beta.npy", mmap_mode="r")), nan=1.)
def sim(cand, K=20, H=5, side=-1, gross=1., cost=5e-4, hcost=5e-4, bor=.01, stop=None, hedge=True, t0=300, t1=T, mask=None, lag=0, detail=False):
    """returns daily series (1x equity, cash earns nothing), positions a day, trades"""
    ret = np.zeros(T); npos = np.zeros(T); pos = {}; trades = []; hprev = 0.
    for t in range(t0, t1):
        pnl = 0.; hnow = 0.
        for q in list(pos):                                                    # value of each open position moves by the day's total return
            p = pos[q]; d = p[0] * RR[t, q]; pnl += side * d - (p[0] * bor / 252 if side < 0 else 0); h = p[1] * qqq[t]; pnl -= side * h if hedge else 0; p[0] += d; p[1] += h; p[2] += 1; p[4] += side * d - (side * h if hedge else 0)
        for s, q in cand[t - 1 - lag] if t - 1 - lag >= 0 else ():             # new ones at today's open
            if len(pos) >= K: break
            if q in pos or not np.isfinite(OO[t, q]) or t > last[q]: continue
            w = gross / K; g = 1 / OO[t, q] - 1; gq = 1 / QO[t] - 1; b = BE[t - 1, q]; d = w * g; h = w * b * gq; pnl += side * d - (side * h if hedge else 0) - w * cost; pos[q] = [w * (1 + g), w * b * (1 + gq), 1, w, side * d - (side * h if hedge else 0) - w * cost, t]
        for q in list(pos):                                                    # exits at today's close
            p = pos[q]
            if p[2] >= H or t >= last[q] or (stop and side * (p[0] / p[3] - 1) < -stop): pnl -= p[0] * cost; trades.append((p[5], t, q, (p[4] - p[0] * cost) / p[3])); del pos[q]
        hnow = sum(p[1] for p in pos.values()) if hedge else 0.; pnl -= abs(hnow - hprev) * hcost; hprev = hnow; ret[t] = pnl; npos[t] = len(pos)
    return (ret, npos, pd.DataFrame(trades, columns=["a", "b", "q", "r"])) if detail else (ret, npos)
def stats(x, m=None, lab="", cash=False, years=True):
    m = (yr >= 2012) if m is None else m; v = x[m] + (bil[m] if cash else 0); e = np.cumprod(1 + v); n = len(v) / 252; c = e[-1] ** (1 / n) - 1; s = v.mean() / v.std() * np.sqrt(252); dd = (1 - e / np.maximum.accumulate(np.r_[1, e])[1:]).max(); yy = yr[m]
    if lab: print(f"{lab:46s} CAGR {100 * c:6.1f} Sharpe {s:5.2f} DD {100 * dd:4.0f}", "|" + " ".join(f"{a % 100}:{100 * (np.prod(1 + v[yy == a]) - 1):+.0f}" for a in np.unique(yy)) if years else "", flush=True)
    return c, s, dd
def cands(r, score, m):
    """rows of nr.parquet that pass m, best score first, per session"""
    v = r[m]; v = v.assign(s=np.asarray(score)[np.asarray(m)]).sort_values(["t", "s"], ascending=[True, False]); c = [()] * T
    for t, g in v.groupby("t"): c[t] = list(zip(g.s.values.tolist(), g.q.values.tolist()))
    return c
if __name__ == "__main__":     # check on a case that can be done by hand
    q = int(np.flatnonzero(ys == "MSFT")[0]); t = 3000; c = [()] * T; c[t] = [(1., q)]; r_, n_, tr = sim(c, K=1, H=3, bor=0, hedge=False, detail=True); x = np.prod(np.r_[1 / OO[t + 1, q], 1 + RR[t + 2:t + 4, q]]); print(tr, "by hand", -(x - 1) - 5e-4 * (1 + x)); assert abs(tr.r[0] + (x - 1) + 5e-4 * (1 + x)) < 1e-6 and abs(r_.sum() - tr.r[0]) < 1e-6
