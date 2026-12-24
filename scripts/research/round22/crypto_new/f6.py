"""Bars to beat, leverage and ruin odds for the Gate Crowd Book (rolling returns and the held-as-sold version)."""
from base import *
from f1 import rep
rd = lambda p: pd.read_csv(p, index_col=0, parse_dates=True).ret
r = rd(HERE / "returns_gate_crowd.csv"); h = rd(D / "tmp_held.csv")["2024":]; P = Pan("2023-08-01"); U = P.uni(100); n = P.net; b = pd.Series(n[:, P.cols.index("BTCUSDT")], P.idx)[r.index]; e = pd.Series(np.array([np.mean(n[t][U[t]]) if U[t].any() else 0 for t in range(len(n))]), P.idx)[r.index]
rep(r, "rolling, 1x"); rep(h, "held as sold 2024 on, 1x"); rep(b * r.std() / b.std(), "bitcoin perp at the same swings"); rep(e * r.std() / e.std(), "all 100 coins at the same swings"); rep(-e * r.std() / e.std(), "short all 100, same swings"); print("cash about 4% a year, Sharpe 0 over bills; t of the rolling mean", round(r.mean() / r.std() * len(r) ** .5, 2), "of weekly", round((w := (1 + r).resample("W").prod() - 1).mean() / w.std() * len(w) ** .5, 2))
rng = np.random.default_rng(3)
for nm, x in (("rolling", r), ("held as sold", h)):
    v = x.to_numpy()
    for lev in (1, 2, 3):
        rep(x * lev, f"{nm} {lev}x"); half = 0
        for _ in range(3000):
            i = (rng.integers(0, len(v) - 21, 53)[:, None] + np.arange(21)).ravel()[: 3 * 365]; q = np.cumprod(1 + lev * (v[i] - v.mean() / 2)); half += q.min() < .5
        print(f"   chance of being down by half within 3 years if the edge is half as big: {100*half/3000:.1f}%")
