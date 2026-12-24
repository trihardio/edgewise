"""A fresh pool, dead companies included: the 400 largest US filers by market value at the last month-end that are NOT in the Nasdaq-100. Same three votes (r126, r126_21, rm126), monthly and weekly, five start days. Bar: SPY with dividends."""
import sys
from sim import *
R2 = D.parents[2]; O = R2 / "round19/us_factory/data"; b = np.load(R2 / "round20/us_fundamentals/data/base.npz"); tt, mc, p = b["t"], b["mc"], b["p"]; stale = b["stale"]; nd = set(int(j) for j in z["j"] if j >= 0); ys = np.load(O / "meta.npz")["YS"].astype(str); ck = np.load(O / "meta.npz")["ciks"].astype(str)
mc = np.where((p >= 5) & (stale <= 3), mc, np.nan); rnk = np.full(mc.shape, 9999.)
ndm = np.zeros(mc.shape, bool)
for k, j in enumerate(z["j"]):
    if j >= 0: ndm[:, j] = M[tt, k]
mc = np.where(ndm, np.nan, mc)
for m in range(len(tt)): h = np.isfinite(mc[m]); rnk[m, h] = pd.Series(mc[m, h]).rank(ascending=False).values
cols = np.flatnonzero((rnk <= 400).any(0)); Kc = len(cols); Rm = np.load(O / "R.npy", mmap_mode="r"); RR = np.nan_to_num(np.array(Rm[:, cols], "f8")); PP = np.load(O / "P.npy", mmap_mode="r"); PR = np.array(PP[:, cols], "f8"); mi = np.searchsorted(tt, np.arange(T), side="right") - 1; MM = (mi[:, None] >= 0) & (rnk[np.maximum(mi, 0)][:, cols] <= 400)
last = np.array([np.flatnonzero(np.isfinite(PR[:, k]))[-1] if np.isfinite(PR[:, k]).any() else 0 for k in range(Kc)]); MM &= np.arange(T)[:, None] <= last
u = np.load(R2 / "round19/rescue_stocks/data/us.npz"); sy = {s: i for i, s in enumerate(u["sym"].astype(str))}; ud = pd.Index(pd.to_datetime(u["day"]).values.astype("datetime64[D]")).get_indexer(days); C = u["C"]; sw = 0
for n, j in enumerate(cols):          # cleaner adjusted closes where the second download has them
    s = ys[j]
    if s in sy: c = np.where(ud >= 0, C[np.maximum(ud, 0), sy[s]], np.nan).astype("f8"); r = c / pd.Series(c).ffill().shift(1).values - 1; h = np.isfinite(r) & np.isfinite(PR[:, n]); sw += (np.abs(RR[h, n] - r[h]) > .05).sum(); RR[h, n] = r[h]
big = np.argwhere(MM & (np.abs(RR) > .5)); print("columns", Kc, "of which without Yahoo", int((ys[cols] == "").sum()), "days replaced (over 5 points apart)", sw, "moves over 50%", len(big)); print([(str(days[t]), ys[cols[k]] or ck[cols[k]], round(RR[t, k], 2)) for t, k in big][:40]); RR = np.clip(RR, -.95, 1.5)
X = np.cumsum(np.log1p(RR), 0); X[~np.isfinite(PR).cumsum(0).astype(bool)] = np.nan; lag = lambda a, n: np.vstack([np.full((n, Kc), np.nan), a[:-n]]); ro = lambda a, n, fn, m: getattr(pd.DataFrame(a).rolling(n, min_periods=m), fn)().values
qm = np.broadcast_to(spy[:, None], RR.shape); mq = ro(qm, 126, "mean", 100); mr = ro(RR, 126, "mean", 100); beta = (ro(RR * qm, 126, "mean", 100) - mr * mq) / ro(qm, 126, "var", 100); res = RR - lag(beta, 1) * qm; rm = lag(ro(res, 105, "mean", 80), 21) / ro(res, 252, "std", 126)
import sim
sim.R, sim.M, sim.K = RR, MM, Kc; sim.VOL = np.full((T, Kc), .02); sim.CAP = np.ones((T, Kc)); SC = {"r126": X - lag(X, 126), "r126_21": lag(X, 21) - lag(X, 126), "rm126": rm}; sim.qqq = spy
def lin(nm, r): a, b_, s = stats(r, *span(2011, 2018)), stats(r, *span(2019, 2026)), stats(r, *span(2011, 2026)); print(f"{nm:26s} {s['cagr']:5.1f}% a year sh {s['sh']:.2f} dd {s['dd']:.0f} alpha {s['alpha']:.1f} t {s['t']:.1f} over {s['over']:.1f} | 11-18 al {a['alpha']:.1f} over {a['over']:.1f} | 19-26 al {b_['alpha']:.1f} over {b_['over']:.1f}", flush=True)
show("SPY", spy); keep = {}
for N in (3, 5, 10, 20):
    r = np.mean([run(s, N, 21, keep=3 * N, offs=range(0, 21, 4)).mean(1) for s in SC.values()], 0); keep[N] = r; lin(f"votes, {N} names", r)
rng = np.random.default_rng(0); W0 = [np.repeat(rng.random((T // 63 + 1, Kc)), 63, 0)[:T] for _ in range(9)]
for N in (3, 10): lin(f"random, {N} names", np.stack([run(s, N, 21, keep=3 * N, offs=range(0, 21, 10)).mean(1) for s in W0], 1))
print(years(keep[3])); np.savez(D / "outside.npz", n3=keep[3], n5=keep[5], n10=keep[10]); log("large companies outside the index", 4, "votes with 3, 5, 10, 20 names on the 400 largest non-members", "fresh pool")
