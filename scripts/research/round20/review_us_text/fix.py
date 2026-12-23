"""The lab's own code with one repair: a stock whose prices simply end was scored as a 50% gain for the short when types were chosen (final.py pool() takes x63, which base.py builds from CL, the series for longs)."""
from neigh import *
import pyarrow.parquet as pq
print([c for c in pq.ParquetFile(W / "lib_e.parquet").schema_arrow.names]); s = pd.read_parquet(W / "lib_e.parquet", columns=["o", "s63"]).set_index("o").s63
J, K = e.j.values, e.ent.values; L = F.LAST[J]; dead = L < K + 63; un = dead & (F.END[J] == 2) & (L < T - 1); bad = un & (L + 1 < K + 63); print("cases", len(e), "ended inside the hold", dead.sum(), "of them unexplained and booked -50%", bad.sum()); print("mean x63 of those", np.nanmean(e.x63.values[bad]).round(3), "stock leg without the loss", np.nanmean(np.expm1(s.reindex(e.index).values[bad])).round(3))
A = types(e)
for ty in ("8-K 2.01+5.02", "8-K 2.01+5.03", "8-K 2.01+3.02", "8-K 2.01+3.03", "8-K 5.01", "8-K 1.01+5.01", "8-K 3.03+5.02", "8-K 3.02+1.01 not 2.03", "form D", "8-K 3.02+7.01", "8-K 3.02+5.02", "8-K 2.03+5.02", "8-K 3.03+7.01"): o = A[ty]; b = pd.Series(bad, e.index)[o].values; x = e.net[o]; print(f"{ty:26s} n {len(o)} booked {b.sum()} net {100 * x.clip(-3, 1).mean():.2f} without them {100 * x[~b].mean():.2f}")
q = e.copy(); fixv = np.where(bad, e.x63.values + .5 * np.exp(s.reindex(e.index).values), np.where(dead, e.x63.values, e.a63.values)); q["a"] = fixv; q["net"] = -np.clip(fixv, -1, 3) - q.f2 * .25 - 2 * F.side_cost(q.mc.values) - .001
for Y in (2018, 2020, 2022, 2024, 2026, 2027): print(Y, "; ".join(f"{x[2].replace('8-K ', '')}({x[0]},{x[1]})" for x in F.rule(q, types(q), Y, 2.5, .02)))
go("as the lab ran it", e, types(e)); go("ended stocks scored at 0", q, types(q)); go("  same, bar 1.75%", q, types(q), shift=-.0025); go("  same, bar 1.5%", q, types(q), shift=-.005); go("  same, bar 2.25%", q, types(q), shift=.0025); go("  same, double cost and borrow", q, types(q), cost=2., borrow=2.); go("  same, one session late", q, types(q), delay=1)
np.savez(H / "fix.npz", **{k: np.array(v) for k, v in res.items()})
yy = yr[t][t >= np.searchsorted(yr, 2015)]
for k, v in res.items(): print(k, " ".join(f"{100 * (np.prod(1 + v[0][yy == y]) - 1):.0f}" for y in range(2015, 2027)))
