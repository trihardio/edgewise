"""The mix with only the goods that have a small contract, sized up again to 10% risk and at most 1x, whole contracts."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): import micro as MI; from micro import *
from lib import scale
from lead import log
SMALL = [c for c in N.index if N[c] < 15000]; print("goods", SMALL)
for nm, k in (("small contracts", SMALL), ("small contracts, no gasoline and heating oil (thin micro market)", [c for c in SMALL if c not in ("GASOILINE", "HEATOIL")])):
    v = scale(q[k].reindex(columns=q.columns).fillna(0), r, cost); y, y2 = run(v, r, cost, 1), run(v, r, cost, 2); log("micro", nm, y, y2)
    print(f"{nm}: fractions 2005 on {sr(y['2005':]):.2f}, 2x {sr(y2['2005':]):.2f}, 05-17 {sr(y['2005':'2017']):.2f}, 18-24Q1 {sr(y['2018':'2024-03']):.2f}, since {sr(y['2024-04':]):.2f}", {a_: float(b_) for a_, b_ in stat(y['2005':]).items()})
    MI.q = v
    for K in (20e3, 40e3, 100e3):
        a, a2, p = whole(K); x = a["2005":]; print(f"   book ${K:,.0f}: 2005 on {sr(x):.2f} (2x {sr(a2['2005':]):.2f}), 05-17 {sr(x[:'2017']):.2f}, 18-24Q1 {sr(x['2018':'2024-03']):.2f}, since {sr(x['2024-04':]):.2f}", {a_: float(b_) for a_, b_ in stat(x).items()}, "goods held", round(float((p['2018':] != 0).sum(axis=1).mean()), 1)); log("micro", f"{nm} {K:.0f}", x, a2["2005":])
        if k is SMALL: x.rename("ret").to_frame().to_parquet(H / f"data/small_{int(K/1000)}k.parquet"); (a if K == 100e3 else x)["1996":].rename("ret").rename_axis("date").to_csv(H / "returns_mix_small_contracts.csv") if K == 100e3 else None
    MI.q = q
