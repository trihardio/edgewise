"""Luck checks for Big Money Lean: the same weight paths given to other members of the month, freely and only among coins of like wildness."""
from r2_lean import *

r, f, can = returns()
z = np.load(H / "data/my_weights.npz")
W, WB = z["W"].astype(float), z["WB"].astype(float)
ix = days + pd.Timedelta(days=1)
s0, s1 = int(np.searchsorted(days, pd.Timestamp("2023-11-01"))), len(days) - 1
net = r - f
tr = np.abs(np.diff(W, axis=0, prepend=np.zeros((1, W.shape[1]))))
g0 = (W * net).sum(1)[s0:s1]
sh = lambda x: x.mean() / x.std() * 365 ** .5
print("before costs: mean a year %.1f%%, Sharpe %.2f" % (g0.mean() * 36500, sh(g0)))
# coin-days with no funding on file: do they carry profit?
nof = (f == 0) & (np.abs(W) > 1e-6)
print("held coin-days with zero funding %.3f, their share of profit %.3f" % (nof[s0:s1].sum() / (np.abs(W) > 1e-6)[s0:s1].sum(), (W * r * nof)[s0:s1].sum() / (W * net)[s0:s1].sum()))
vol = pd.DataFrame(r).rolling(20, min_periods=5).std().shift(2).fillna(.06).to_numpy()
mon = ix.to_period("M")
blocks = [np.flatnonzero(mon == p) for p in mon[s0:s1].unique()]
rng = np.random.default_rng(3)
for mode in ("any member", "same wildness fifth"):
    out = []
    for _ in range(int(sys.argv[1]) if len(sys.argv) > 1 else 500):
        g = np.zeros(len(ix))
        for b in blocks:
            m = np.flatnonzero(M[b].any(0) | (np.abs(W[b]).sum(0) > 0))
            if mode == "any member":
                grp = [m]
            else:
                grp = np.array_split(m[np.argsort(vol[b[0], m])], 5)
            for q in grp:
                p = rng.permutation(q)
                g[b] += (W[np.ix_(b, q)] * net[np.ix_(b, p)]).sum(1)
        out.append((g[s0:s1].mean() * 365, sh(g[s0:s1])))
    o = np.array(out)
    print(mode, "null mean %.3f sd %.3f, Sharpe mean %.2f sd %.2f; as good by return %.3f, by Sharpe %.3f" % (o[:, 0].mean(), o[:, 0].std(), o[:, 1].mean(), o[:, 1].std(), (o[:, 0] >= g0.mean() * 365).mean(), (o[:, 1] >= sh(g0)).mean()))
# before / after October 2025
for a, b in (("2023-11-01", "2025-09-30"), ("2025-10-01", "2026-12-22")):
    k = (ix >= a) & (ix <= b)
    x = ((W * net).sum(1) - tr.sum(1) * .0015)[k]
    w = pd.Series(x, ix[k]).resample("W").sum()
    print(a, b, stat(pd.Series(x, ix[k])), "weekly t", round(float(w.mean() / w.std() * len(w) ** .5), 2))
# age of the coin, and Binance alone back to December 2022
age = np.array([np.argmax(np.isfinite(O[:, j])) for j in range(len(C))])
first = grid.values[age].astype("datetime64[us]")
for n, k in (("coins with a year of prices", (days.values[:, None] - first[None]) > np.timedelta64(365, "D")), ("coins under a year", (days.values[:, None] - first[None]) <= np.timedelta64(365, "D"))):
    print(n, stat(pd.Series(((W * net - tr * .0015) * k).sum(1), ix).iloc[s0:s1]), "gross", round(float((np.abs(W) * k)[s0:s1].sum(1).mean()), 2))
fb = facts("B", M)
s2 = int(np.searchsorted(days, pd.Timestamp("2022-12-01")))
A = np.zeros_like(W)
for v in itertools.product(fb, (.1, .2, .3), (0, .1, .2), (1, 3, 7)):
    A += book(fb[v[0]], can, *v[1:], s2) / 243
print("Binance alone from December 2022", stat(pd.Series(pnl(A, r, f, .0015)[0], ix).iloc[s2:s1]))
# cheat: values one day early
print("one day of the future (must be better if the clock is right)", end=" ")
r2, f2, _ = returns(4, 0)
print(stat(pd.Series((W * (r2 - f2)).sum(1) - tr.sum(1) * .0015, ix).iloc[s0:s1]))
