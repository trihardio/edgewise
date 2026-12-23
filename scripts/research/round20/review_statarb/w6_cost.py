"""Weekend: what a $10,000 slot (100,000 account, 10 slots) and a $1,000 slot would have paid at entry from the measured depth, and the chain at that cost."""
import itertools, warnings; warnings.filterwarnings("ignore")
from w1_panel import *
r = pd.read_parquet(OUT / "wk_depth.parquet")
def impact(q, a, b):   # book spread evenly inside 0-0.2% (a dollars) and 0.2-1% (b-a dollars)
    if q <= a: return .001 * q / a
    x = min(q, b) - a; far = .002 + .008 * x / max(b - a, 1); return (a * .001 + x * (.002 + far) / 2 + max(q - b, 0) * .01) / q
for Q in (1e3, 1e4, 2.5e4):
    c = np.array([impact(Q, a, b) for a, b in zip(r.d02, r.d1)]); print(f"slot ${Q:,.0f}: impact mean {c.mean():.3%} median {np.median(c):.3%} 90% {np.quantile(c, .9):.3%}; Sep-Dec mean {c[(r.t >= '2026-09-01').to_numpy()].mean():.3%}")
c1 = np.mean([impact(1e4, a, b) for a, b in zip(r.d02, r.d1)]) + .0005
for nm, c in (("lab cost 0.15%", .0015), (f"measured, $10k slot {c1:.2%}", c1), ("0.40%", .004)):
    D = {}
    for k in itertools.product([0, 1], [.015, .02, .03, .04, .06], EXH): D[k] = daily(run(*k, cost=c))
    ch, pk = chain(D); X = pd.DataFrame(D); m = X.mean(axis=1)[X.index.month >= 7]; tot = [st(X[k][X.index.month >= 7])[0] for k in X]
    print(nm, "| chain", np.round(st(ch), 2), "| average of 30", np.round(st(m), 2), "| the 30 versions Jul-Dec: min/median/max", np.round([min(tot), np.median(tot), max(tot)], 1))
    if nm.startswith("measured"): ch.index = ch.index.tz_localize(None); ch.rename_axis("date").rename("ret").to_csv(OUT.parent / "returns_weekend_snapback_corrected.csv"); print("  by month", {int(a): round(100 * float(g.sum()), 1) for a, g in ch.groupby(ch.index.month)})
