"""Gate + OKX lean: the half-yearly choice moved to every other month of the half year, random filters for Gate alone, coin cut at each tail, chance of halving."""
from p3lib import *
r, f, can = rl.returns(); days = rl.days; ix = days + pd.Timedelta(days=1); s1 = len(days) - 2; s0 = int(np.searchsorted(days, pd.Timestamp("2024-04-01"))); first = pd.Timestamp("2025-01-01"); rng = np.random.default_rng(11)
rl.Z = {k: rl.Z[k] for k in rl.Z.files if k[:2] in ("B_", "G_")} | {f"X_{k}": v for k, v in okx(rl.C, days).items()}; G, X = rl.facts("G", rl.M), rl.facts("X", rl.M)
R = books({k: rl.rk(G[k] + X[k]) for k in G}, r, f, can, s0)[s0:s1]; i = ix[s0:s1]; res = {}
for off in range(6):                                                                     # first choice 1 January 2025, then every six months from 1 January + off months
    pts = [first] + [t for t in pd.date_range(first + pd.DateOffset(months=off or 6), i[-1], freq="6MS")]; o = []
    for a, b in zip(pts, pts[1:] + [i[-1] + pd.Timedelta(days=1)]):
        m = i < a - pd.Timedelta(days=1); k = np.argsort(-(R[m].mean(0) / R[m].std(0)))[:20]; o.append(pd.Series(R[(i >= a) & (i < b)][:, k].mean(1), i[(i >= a) & (i < b)]))
    res[off] = pd.concat(o); print("choice moved by", off, "months", sm(res[off]))
print("mean of the six", sm(pd.concat(res, axis=1).mean(axis=1)))
Q = {k: np.where(np.isfinite(X[k]), G[k], np.nan) for k in G}; go = lambda s: rl.stat(pd.Series(rl.pnl(sum_(s), r, f, .0015)[0], ix)[s0:s1])["sharpe"]


def sum_(s):
    av = np.zeros(r.shape, "float32"); books({k: rl.rk(v) for k, v in s.items()}, r, f, can, s0, each=lambda j, w: av.__iadd__(w / len(VERS))); return av


own = go(Q); share = np.isfinite(X["both", 1])[s0:s1].sum() / np.isfinite(G["both", 1])[s0:s1].sum(); nul = [go({k: np.where(m, v, np.nan) for k, v in G.items()}) for m in (np.broadcast_to(rng.random(rl.M.shape[1]) < share, rl.M.shape) for _ in range(30))]
print("Gate's lean on OKX's coins, Sharpe", own, "| on random coins, the same share: mean", round(np.mean(nul), 2), "best", round(max(nul), 2), "as good", sum(n >= own for n in nul), "of 30")
