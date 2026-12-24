"""Luck check on the full quotes: the last moves handed to the wrong days (whole walk-forward refitted), and equity without the best days."""
import sys
from check import *
m, q = load(); Q = pd.concat([q, extra()]).drop_duplicates(["t", "ts"]); L = lines(m, Q); days = pd.date_range("2026-07-01", "2026-12-23").values; rng = np.random.default_rng(3)
def go(L): a, _ = predict(L); return pro(a[a.day >= "2026-07-01"], days)[0]
real = go(L); R = []
for i in range(int(sys.argv[1])):
    U = L.groupby(["s", "day"]).u.first(); V = pd.concat([pd.Series(rng.permutation(g.values), g.index) for _, g in U.groupby(level=0)]); z = L.copy(); z["u"] = V.reindex(pd.MultiIndex.from_frame(L[["s", "day"]])).to_numpy(); r = go(z); R.append((100 * ((1 + r).prod() - 1), r.mean() / r.std() * len(r) ** .5))
R = np.array(R); e = 100 * ((1 + real).prod() - 1); print(f"real {e:.1f}%, shuffled moves: mean {R[:,0].mean():.1f}%, 95% {np.quantile(R[:,0], .95):.1f}%, best {R[:,0].max():.1f}%, share at or above real {(R[:,0] >= e).mean():.3f}, n {len(R)}")
b = np.array([(1 + rng.choice(real.values.reshape(-1)[:176].reshape(22, 8), 22).ravel()).prod() - 1 for _ in range(5000)]) * 100; print("8-day block bootstrap of the total, 5/50/95%", np.quantile(b, [.05, .5, .95]).round(1), "share below zero", (b < 0).mean())
