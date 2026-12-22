"""Gap A inventory: what it earns after each event. gap.py [design|sealed]"""
import sys
import numpy as np
import pandas as pd
import events as V
from flow import fwd, shift_luck
mode = sys.argv[1] if len(sys.argv) > 1 else "design"
M = V.Mkt(mode); E = V.market(M); C = V.coin(M)
h = pd.read_parquet(V.H.parents[1] / f"round17/gap/cache/inventory_{mode}_h.parquet")
r = h.ret.reindex(M.idx).fillna(0).to_numpy()
lo, hi = M.idx.searchsorted(pd.Timestamp("2020-09-01" if mode == "design" else "2024-01-01", tz="UTC")), M.n - 80
E["PUMP any"], E["DUMP any"] = (V.dedupe(np.isin(np.arange(M.n), C[k][:, 0])) for k in ("PUMP", "DUMP"))
rng = np.random.default_rng(3); rows = []
for k in (24, 72):
    y = fwd(r, k) * 100; b = y[lo:hi].mean()
    for e, ev in E.items():
        ev = ev[(ev >= lo) & (ev < hi)]; v = y[ev]; at = r[ev] * 100
        rows.append((e, k, len(ev), at.mean(), v.mean(), b, v.min(), (shift_luck(y, ev, lo, hi, rng) <= v.mean()).mean() * 100))
o = pd.DataFrame(rows, columns="event hours n in_event_hour after usual worst_after luck_pct".split())
o.to_csv(V.H / f"out/map_gap_{mode}.csv", index=False); print(o.round(3).to_string(index=False))
print("one full exit and return costs about 75%% x 2 x 0.17-0.35%% = 0.26-0.53%% of the account; worst single day %.2f%%" % (pd.Series(r, M.idx).groupby(M.idx.floor("D")).sum().min() * 100))
