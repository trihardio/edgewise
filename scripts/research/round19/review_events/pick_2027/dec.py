"""December 1-21 2026 hourly bars and funding from the Binance API, laid over the extended memmaps."""
import sys, re, time, json
sys.path.insert(0, "./src")
import numpy as np, pandas as pd
from load import *
from edgewise.data import binance_budget as bb
from edgewise.screener.crypto import _get
from concurrent.futures import ThreadPoolExecutor
S = list(pd.read_csv(D/"syms.csv").s); J = {s: j for j, s in enumerate(S)}
pr = pd.read_parquet(P/"pit_rank.parquet"); pr = pr[pr.exchange == "binance"]
want = set(pr[(pr.month == "2026-12-01") & (pr["rank"] <= 100)].symbol) | set(pr[(pr.month == "2026-11-01") & (pr["rank"] <= 100)].symbol)
v = pd.read_csv(R/"scripts/research/round19/events/data/venue_first.csv", parse_dates=["first"]); c = set(v[v["first"] >= "2026-10-28"].coin)
want |= {s for s in S if re.sub(r"^(1000000|1000|1M)(?=[A-Z])", "", s[:-4]) in c}; want = sorted(s for s in want if s in J)
a, b = int(pd.Timestamp("2026-11-28", tz="UTC").timestamp()*1000), int(pd.Timestamp("2026-12-22", tz="UTC").timestamp()*1000)
def one(s):
    with bb.bulk():
        k = _get("https://fapi.binance.com/fapi/v1/klines", symbol=s, interval="1h", startTime=a, endTime=b-1, limit=1000)
        f = _get("https://fapi.binance.com/fapi/v1/fundingRate", symbol=s, startTime=a, endTime=b-1, limit=1000)
    return s, k, f
with ThreadPoolExecutor(4) as ex: got = list(ex.map(one, want))
json.dump(got, open(D/"dec_raw.json", "w"))
m = {k: np.load(D/f"{k}.npy", mmap_mode="r+") for k in ("open", "high", "low", "close", "qv", "fund")}; i0 = T.get_loc(pd.Timestamp("2026-12-01", tz="UTC")); bad = 0
for s, k, f in got:
    d = pd.DataFrame(k).iloc[:, [0, 1, 2, 3, 4, 7]].astype(float); d.index = pd.to_datetime(d[0].astype("int64"), unit="ms", utc=True); d = d.reindex(T[i0-24:]); j = J[s]
    old = np.asarray(m["close"][i0-24:i0, j]); bad += np.nanmax(np.abs(d.iloc[:24, 4].values/old-1)) > 1e-5 if np.isfinite(old).any() else 0
    for n, c_ in zip(("open", "high", "low", "close", "qv"), (1, 2, 3, 4, 7)): m[n][i0:, j] = d[c_].values[24:]
    if f: z = pd.Series([float(x["fundingRate"]) for x in f], pd.to_datetime([x["fundingTime"] for x in f], unit="ms", utc=True).floor("h")); m["fund"][i0:, j] = z.groupby(level=0).sum().reindex(T[i0:]).fillna(0).values
print(len(want), "coins", "mismatching Nov 30 bars", bad, "dead/no bars", [s for s, k, f in got if len(k) < 300])
