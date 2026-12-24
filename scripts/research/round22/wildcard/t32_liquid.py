"""Does the result need names that hardly trade on a Sunday evening? Rolling chain at 0.20% a side for bigger names, and the simple rule without the trades that could not be filled."""
from weekend_final import *
X = Data(); wins = closures("2026-01-28", "2026-12-24")
for lo in (1e6, 5e6, 2e7, 5e7): o, _, _ = rolling(X, wins, fee=5e-4, slip=1.5e-3, lo=lo); line(f"rolling, names over ${lo/1e6:.0f}m a day", o)
V = {}; r, k = {}, {}
for w in wins:
    q = trades(X, w, btc=.2)
    if q is None: continue
    for s in q.index:
        if s not in V: y = pd.read_parquet(D / f"{s}.parquet", columns=["qv"]); y.index = pd.DatetimeIndex(y.index).tz_localize(None); V[s] = y.qv
    a = np.array([min(V[s].get(w[1] - DAY + 20 * H, 0), V[s].get(w[1] + 3 * H, 0)) for s in q.index]); sig = np.array([V[s].loc[w[1] - DAY + 15 * H:w[1] - DAY + 18 * H].sum() for s in q.index]); n = q.w * (q.g - q.fund) - 2 * q.w.abs() * 2e-3
    r[w[1]] = (n.sum(), n[a >= 2000].sum(), n[a >= 20000].sum(), n[sig >= 20000].sum(), (sig >= 20000).sum())
R = pd.DataFrame(r, index=["all", "fillable 2k", "20k in both hours", "20k traded 15:00-19:00 (known)", "names"]).T
for c in R.columns[:4]: line("simple+filter, " + c, R[c])
print("names a closure with the known test", R.names.mean().round(1) if False else R["names"].mean().round(1)); u = X.v.iloc[-1]; print("names over $1m / $5m / $20m / $50m a day now:", [(u > z).sum() for z in (1e6, 5e6, 2e7, 5e7)])
