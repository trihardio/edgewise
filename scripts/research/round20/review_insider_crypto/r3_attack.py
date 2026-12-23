"""Attacks on Big Money Lean with the reviewer's own weights (average of the 243 follow versions)."""
from r2_lean import *

r, f, can = returns()
W = np.load(H / "data/my_weights.npz")["W"].astype(float)
ix = days + pd.Timedelta(days=1)
s0, s1 = int(np.searchsorted(days, pd.Timestamp("2023-11-01"))), len(days) - 1
S = lambda x: stat(pd.Series(x, ix).iloc[s0:s1])
tr = np.abs(np.diff(W, axis=0, prepend=np.zeros((1, W.shape[1]))))
base = (W * r - W * f - tr * .0015)
print("base", S(base.sum(1)), "gross exposure", round(float(np.abs(W[s0:s1]).sum(1).mean()), 2), "net", round(float(W[s0:s1].sum(1).mean()), 3), "turnover a day", round(float(tr[s0:s1].sum(1).mean()), 3))
# rebalancing from drifted weights
pr = (W * (r - f)).sum(1)
dr = np.vstack([np.zeros((1, W.shape[1])), (W * (1 + r) / (1 + pr[:, None]))[:-1]])
td = np.abs(W - dr)
print("cost on drifted weights", S((W * (r - f)).sum(1) - td.sum(1) * .0015), "turnover", round(float(td[s0:s1].sum(1).mean()), 3))
# cost by wildness: half a daily sd x 5%: a coin that swings 20% a day pays 1% a side
vol = pd.DataFrame(r).rolling(20, min_periods=5).std().shift(2).fillna(.06).to_numpy()
for m in (.03, .05):
    c = np.maximum(.0015, vol * m)
    print(f"cost = max(0.15%, {m} x daily swing)", S((W * (r - f)).sum(1) - (td * c).sum(1)), "mean cost a side %", round(100 * float((td * c)[s0:s1].sum() / td[s0:s1].sum()), 3))
# sides
for n, k in (("long", W > 0), ("short", W < 0)):
    print(n, "side: price", S((W * r * k).sum(1)), "funding a year %", round(-100 * 365 * float((W * f * k)[s0:s1].sum(1).mean()), 1))
b = r[:, C.index("BTCUSDT")]
x = pd.DataFrame({"y": base.sum(1), "b": b, "m": np.where(M, r, np.nan)[:, :].mean(1) if False else np.nanmean(np.where(M, r, np.nan), 1)}, ix).iloc[s0:s1]
import numpy.linalg as la
co = la.lstsq(np.column_stack([np.ones(len(x)), x.b, x.m]), x.y, rcond=None)[0]
print("alpha a day %", round(100 * co[0], 4), "beta BTC", round(co[1], 3), "beta alts", round(co[2], 3))
# coins
pc = pd.Series(base[s0:s1].sum(0), C).sort_values()
tot = pc.sum()
print("sum of coin profit", round(tot, 3), "best", pc.tail(10)[::-1].round(3).to_dict(), "worst", pc.head(10).round(3).to_dict())
for n, dropc in (("10 best", list(pc.tail(10).index)), ("10 worst", list(pc.head(10).index)), ("10 best and 10 worst", list(pc.tail(10).index) + list(pc.head(10).index)), ("20 best", list(pc.tail(20).index))):
    k = ~np.isin(C, dropc)
    print("without", n, S(base[:, k].sum(1)))
cd_ = pd.Series(base[s0:s1].ravel()).sort_values()
print("coin-days: share of profit in the best 20", round(cd_.tail(20).sum() / tot, 2), "worst 20", round(cd_.head(20).sum() / tot, 2))
i = np.argsort(base[s0:s1].ravel())[::-1][:12]
print([(str(ix[s0 + a // len(C)])[:10], C[a % len(C)], round(W[s0 + a // len(C), a % len(C)], 3), round(r[s0 + a // len(C), a % len(C)], 2)) for a in i])
# clocks
for hour, lag in ((4, 1), (8, 1), (12, 1), (4, 2), (4, 3), (4, 5)):
    r2, f2, _ = returns(hour, lag)
    print("fill at", hour, "UTC, day +", lag, S((W * (r2 - f2)).sum(1) - tr.sum(1) * .0015))
r0, f0, _ = returns(0, 1)
print("fill at 00 UTC", S((W * (r0 - f0)).sum(1) - tr.sum(1) * .0015))
# weekly t and block bootstrap
y = pd.Series(base.sum(1), ix).iloc[s0:s1]
w = y.resample("W").sum()
print("weekly t", round(float(w.mean() / w.std() * len(w) ** .5), 2))
rng = np.random.default_rng(1)
n = len(y); B_ = 20
bs = [y.to_numpy()[np.concatenate([np.arange(a, a + B_) % n for a in rng.integers(0, n, n // B_)])].mean() * 365 for _ in range(4000)]
print("block bootstrap: mean a year, 5 / 50 / 95", np.round(np.percentile(bs, (5, 50, 95)), 3), "below zero", np.mean(np.array(bs) < 0))
for a, b_ in (("2023-11", "2024-06"), ("2024-07", "2025-03"), ("2025-04", "2025-09"), ("2025-10", "2026-03"), ("2026-04", "2026-09"), ("2026-10", "2026-12")):
    print(a, b_, stat(y[a:b_]))
