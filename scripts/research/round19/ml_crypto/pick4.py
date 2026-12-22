"""Could the winner picker be an accounting trick? Buy-and-hold tranches, delisting squeezes, capped jumps, bigger coins only, bad prints."""
from pick2 import *
s = slice("2022", None); Z = pd.read_parquet(ME / "data/T_pick.parquet").astype(float); net0, ret0 = P.net.copy(), P.ret.copy()
def go(nm, z): log("pick4", nm, pnl(P, (z + MK.mul(z.sum(axis=1), axis=0)) / 2))
go("base, gross 1", Z)
dead = [c for c in P.cols if P.c[c].last_valid_index() is not None and P.c[c].last_valid_index() < P.idx[-1]]
for c in dead:
    k = P.idx.get_loc(P.c[c].last_valid_index()); P.net.iloc[k - 2:k + 1, P.cols.index(c)] = 0
go(f"last 3 days of {len(dead)} delisted coins earn 0", Z); P.net = net0.copy()
for cap in (1., .5): P.net = net0.clip(upper=cap); go(f"daily gains capped at +{cap:.0%}", Z)
P.net = net0.copy()
for mn in (3e6, 5e6, 10e6): z = Z.where(P.med >= mn, 0); go(f"longs only where median day >= ${mn / 1e6:.0f}m", z.div(z.sum(axis=1).clip(lower=.05), axis=0))
w = Z.shift(1).fillna(0)[s]; c = (w * net0[s]).stack().nlargest(15); nx = net0.shift(-1); print("top coin-days: contribution, that day, next day"); print("; ".join(f"{t.date()} {k[8:-4]} {v:.3f} {net0.at[t, k]:+.2f} {nx.at[t, k]:+.2f}" for (t, k), v in c.items()), "| sum", round(c.sum(), 2))
# real tranches: each day 1/14 of the money goes into that day's targets and is left alone for 14 days, longs and shorts alike
D = {k: base(k.split()[0], int(k.split()[1]), 1) for k in [f"{sl}_{m} {N}" for sl in ("small", "all") for m in ("up30", "up100", "mean", "updn") for N in (10, 30)]}; day1 = (sum(D.values()) / len(D) + MK) / 2
r, f, A = ret0.fillna(0).to_numpy(), P.fp.to_numpy(), day1.to_numpy(); n = len(A); x = np.zeros(n); H = 14
for t0 in range(P.idx.searchsorted(pd.Timestamp("2021-12-10", tz="UTC")), n - 1):
    v = A[t0].copy(); x[t0 + 1] -= (np.abs(v) * P.side).sum() / H; eq = 1.
    for t in range(t0 + 1, min(t0 + 1 + H, n)):
        x[t] += (v * (r[t] - f[t])).sum() / H; v = v * (1 + r[t])
    x[min(t0 + H, n - 1)] -= (np.abs(v) * P.side).sum() / H
log("pick4", "buy-and-hold tranches, no daily rebalance", pd.Series(x, P.idx))
