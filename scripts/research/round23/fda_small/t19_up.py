"""The other side: drug companies that open 15/30/80% higher, with or without an 8-K, shorted at the opening or the first close."""
from bad_news import *
e = pd.read_parquet(W / "e_gap.parquet"); e = e[(e.p >= 1) & (e.mc >= 2e7) & (e.mc < 2e9) & (e.dv > 1e5) & ~(e.since <= 21) & (e.gap > .14)]; e["f2"] = [np.nanmax([a, FEE[min(int(k) + 1, T - 1), int(j)]]) for a, k, j in zip(e.fee, e.k, e.j)]
for lo, hi in ((1.15, 1.3), (1.3, 1.8), (1.8, 99)):
    for k8 in (True, False):
        q = e[(e.gap > np.log(lo)) & (e.gap <= np.log(hi)) & (e.k8 == k8) & (e.f2 < 9)]
        if len(q) < 20: continue
        for m in ("open", "close"): z = q if m == "open" else q.assign(op=0); S = avg({H: sim(z, H) for H in (5, 10, 21)}); show(f"up {lo}-{hi} {'8-K' if k8 else 'no 8-K'} {m}", S, avg({H: sim(z, H, cost=2, borrow=2) for H in (5, 10, 21)})); print("     worst trades %", (100 * S["tr"].net.nsmallest(3)).round(0).tolist(), "fee median", q.f2.median().round(2))
