"""How much of the coin money is needed on the exchange: worst day, week and month of the two coin books together at 1x, real days 2022 to November 2026, and how far the money there falls before a monthly top-up."""
from sim import *
idx, X = hist(1); w = np.array([.56, .44]); c = pd.DataFrame(X[:, :2], idx, columns=B6[:2]); r = pd.Series(np.where(idx < "2025-01-01", c.flowc, c @ w), idx)
for n in (1, 7, 30): z = (1 + r).rolling(n).apply(np.prod, raw=True) - 1; print(n, "days, worst", round(100 * z.min(), 1), "on", z.idxmin().date(), "| 1 in 1000", round(100 * z.quantile(.001), 1))
for f in (2., 2.25, 2.5, 3.):
    for st in (0., .2, .3, .4):
        e = (1 + f * r); g = pd.Series([1 - (1 - e[i:i + 30].cumprod().min()) / (1 - st) for i in range(0, len(e) - 30)], idx[:len(e) - 30]); print(f"coins {f}x, {st:.0%} outside: positions per exchange dollar {f * 1.236 / (1 - st):.1f}, least left of the exchange money inside a month {100 * g.min():.0f}% ({g.idxmin().date()}), at the worst prices of 10 Oct 2025 left {100 * (1 - f * .2625 / (1 - st)):.0f}%")
