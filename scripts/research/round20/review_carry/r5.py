"""Is lendingRate == rate really a full pool, or a coin still on the old single rate? Look at the trades and at the coin's own neighbours in time."""
import sys

sys.path.insert(0, "scripts/research/round20/review_carry")
import numpy as np
import pandas as pd

import rv

L = rv.lend_table(True)
lab = pd.read_parquet(rv.D + "rev_trades_final.parquet")
s = lab[lab.a >= "2026-04-14"].sort_values("a")
for r in s.itertuples():
    x = L[r.coin]; x = x[x.rate.notna()]
    w = x[r.a - pd.Timedelta(hours=1): r.a + pd.Timedelta(hours=1)]
    h = x[r.a: r.b]
    u = x["2026-04-14":]; u = u.lend / u.rate
    p = x[r.a - pd.Timedelta(days=3): r.a]
    print(r.coin, r.a.date(), r.b.date(), "net %.1f%%" % (r.net * 100), "rate at entry", w.rate.round(3).tolist(), "lent", (w.lend / w.rate).round(2).tolist(), "| hours held with pool under 97%%: %.0f%%" % ((h.lend / h.rate < .97).mean() * 100),
          "| 3 days before %.0f%%" % ((p.lend / p.rate < .97).mean() * 100), "| coin, share of hours under 97%% since 14 Apr %.0f%% of %d" % ((u < .97).mean() * 100, len(u)))
z = pd.concat([v["2026-04-20":].assign(c=c) for c, v in L.items() if len(v["2026-04-20":])]); z = z[z.rate.notna()]; z["u"] = z.lend / z.rate
f = z[z.u >= .999]
print("rate when both fields are equal:", f.rate.quantile([.05, .25, .5, .75, .95]).round(3).to_dict(), "| most common", f.rate.round(2).value_counts().head(8).to_dict())
g = z.groupby("c").u.agg(["min", "size"]); print("coins whose two fields never differ since 20 April:", g.index[g["min"] > .999].tolist())
