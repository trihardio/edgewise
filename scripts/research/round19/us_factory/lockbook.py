"""Lock-up Fade: short recent IPOs into the end of the 180-day lock-up, IWM long against them. Every version -> data/lock_grid.npz"""
from sim import *
import itertools
IW = etf("IWM"); RT = np.array(R); j_ = np.flatnonzero((END == 2) & (LAST < T - 1)); RT[LAST[j_] + 1, j_] = 0; a0 = int(np.searchsorted(days, np.datetime64("2011-01-01")))
C = pd.read_parquet(D / "ipo.parquet"); MC, Pf, DV20 = (np.load(D / f"{k}.npy", mmap_mode="r") for k in ("MC", "Pf", "DV20"))
def trades(back, out, flt, dv):
    """short at the close `back` sessions before day 180, cover at the close `out` sessions from it; facts as of the entry's prior close"""
    r = []
    for c in C.itertuples():
        t = c.e - back
        if t - c.fp < 40 or t + 1 >= T: continue   # still ahead
        while t < min(c.e - back + 3, T - 1) and not np.isfinite(P[t, c.j]): t += 1
        if not np.isfinite(P[t, c.j]) or t > c.last: continue
        g = np.prod(1 + RT[c.fp + 1:t, c.j].astype("f8")) - 1; mc, d, p = MC[t - 1, c.j], DV20[t - 1, c.j], Pf[t - 1, c.j]
        if not p >= 5 or (np.isfinite(d) and d < dv) or (not np.isfinite(d) and not mc >= 5e8): continue
        if {"big": mc >= 1e9, "win": g >= .3, "either": mc >= 1e9 or g >= .3, "both": mc >= 1e9 and g >= .3, "all": True}[flt]:
            x = min(c.e + out, T - 1)
            while x < T - 1 and not np.isfinite(P[x, c.j]) and x < c.last: x += 1
            r.append((t, c.j, x, mc, g))
    return pd.DataFrame(r, columns=["ent", "j", "ex", "mc", "g"]).sort_values(["ent", "g"], ascending=[True, False])
def book(tr, w=.10, slots=10, mult=1.0, borrow=.25, hedge=True, detail=False):
    tr = tr[tr.ent >= a0]; pnl = np.zeros(T); op = []; it = 0; E, J, X_, M = tr.ent.values, tr.j.values, tr.ex.values, tr.mc.values; res = []; G = np.zeros(T)
    for t in range(a0, T):
        g = 0.0; keep = []
        for p in op:   # [size at entry as share of equity, stock, exit, cost, value now, pnl]
            r = RT[t, p[1]]; d = -p[4] * r - p[4] * borrow / 252 + (p[4] * IW[t] if hedge else 0); p[4] *= 1 + r; g += d; p[5] += d
            if t >= p[2]: g -= p[4] * p[3]; p[5] -= p[4] * p[3]; res.append((p[6], p[1], t, p[5] / p[0]))
            else: keep.append(p)
        op = keep; held = {p[1] for p in op}
        while it < len(E) and E[it] == t:
            if len(op) < slots and J[it] not in held: c = (.0008 if M[it] >= 1e9 else .002) * mult + (.0005 * mult if hedge else 0); g -= w * c; op.append([w, J[it], X_[it], c, w, -w * c, t]); held.add(J[it])
            it += 1
        pnl[t] = g; G[t] = sum(p[4] for p in op)
        for p in op: p[4] /= 1 + g; p[0] /= 1 + g; p[5] /= 1 + g
    s = pd.Series(pnl[a0:], pd.DatetimeIndex(days[a0:])); return (s, pd.DataFrame(res, columns=["ent", "j", "ex", "ret"]), G[a0:]) if detail else s
if __name__ == "__main__":
    V = list(itertools.product((10, 15, 20), (-1, 0, 3), ("big", "win", "either", "both", "all"), (2e6, 1e7))); S = []; inf = []
    for v in V: s, tr, G = book(trades(*v), detail=True); S.append(s.values); q = stats(s); inf.append((*v, len(tr), round(100 * tr.ret.mean(), 2), round(100 * (tr.ret > 0).mean()), round(G.mean(), 2), *q.values()))
    I = pd.DataFrame(inf, columns="back out flt dv n tr win gross cagr sh dd".split()); I.to_csv(D / "lock_info.csv", index=False); np.savez(D / "lock_grid.npz", S=np.array(S).T, days=days[a0:]); print("Sharpe pct 10/50/90", np.percentile(I.sh, [10, 50, 90]), "positive", (I.cagr > 0).mean()); print(I.sort_values("sh").iloc[::8].to_string(index=False)); v = (15, 0, "either", 2e6)
    s, tr, G = book(trades(*v), detail=True); print(v, stats(s), by_year(s)); print("2x cost", stats(book(trades(*v), mult=2)), "borrow 50%", stats(book(trades(*v), borrow=.5)), "no hedge", stats(book(trades(*v), hedge=False)))
