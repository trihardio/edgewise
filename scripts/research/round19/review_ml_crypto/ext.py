"""Extend every panel to 2026-12-21 with the December bars the lab downloaded from Binance's public API (raw bars only, no lab facts)."""
import os
from panel import *
L = "./scripts/research/round19/ml_crypto/data/dec_"
os.makedirs("data/ext", exist_ok=True)
nd = pd.date_range("2026-12-01", "2026-12-21", tz="UTC"); ix = days.append(nd)
h, p, s, f = (pd.read_parquet(f"{L}{k}.parquet").reset_index() for k in "hpsf")
print({k: (x.sym.nunique(), str(x.t.min()), str(x.t.max())) for k, x in zip("hpsf", (h, p, s, f))})
for x in (h, p, s, f): x["d"] = x.t.dt.floor("D")
pv = lambda x, c, how: x.groupby(["d", "sym"])[c].agg(how).unstack()
h = h.sort_values("t"); tr = h[h.qv > 0].groupby("sym").t.max(); h = h[h.t <= h.sym.map(tr)]
last = O.columns
f["dp"] = (f.t - pd.Timedelta(minutes=1)).dt.floor("D")
n = {"open": pv(h[h.t.dt.hour == 0], "open", "first"), "open1": pv(h[h.t.dt.hour == 1], "open", "first"), "high": pv(h, "high", "max"), "low": pv(h, "low", "min"),
     "close": pv(h, "close", "last"), "qv": pv(h, "qv", "sum"), "taker": pv(h, "tb", "sum") / pv(h, "qv", "sum"),
     "fsig": pv(f, "f", "sum"), "fpnl": f.groupby(["dp", "sym"]).f.sum().unstack(), "sqv": pv(s, "qv", "sum"), "stk": pv(s, "tbq", "sum") / pv(s, "qv", "sum")}
for k, v in n.items():
    a = rd(k); b = v.reindex(index=nd, columns=a.columns)
    # overlap check on the join: last old value against first new one
    print(k, a.shape, "new coverage", int(b.iloc[10].notna().sum()), "median ratio new/old", round(float((b.mean() / a.iloc[-21:].mean()).median()), 2))
    pd.concat([a, b]).astype("float32").to_parquet(f"data/ext/{k}.parquet")
a = rd("prem", "data/"); b = pv(p, "p", "mean").reindex(index=nd, columns=a.columns); print("prem", int(b.iloc[10].notna().sum()), float(b.mean().median()), float(a.iloc[-21:].mean().median()))
pd.concat([a, b]).astype("float32").to_parquet("data/ext/prem.parquet")
