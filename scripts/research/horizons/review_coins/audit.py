"""Check the raw daily files and the monthly top-250 list, before any score. Reads only."""
import glob
import json
import os

import numpy as np
import pandas as pd

D = "data/cache/binance_vision/"
pit = json.load(open(D + "pit_top250.json", encoding="utf-8"))
listed = set(sum(pit.values(), []))
C, Q, jumps, zero = {}, {}, [], 0
for f in sorted(glob.glob(D + "spot_1d/*.parquet")):
    s = os.path.basename(f)[:-8]
    d = pd.read_parquet(f, columns=["open", "close", "quote_volume"])
    C[s], Q[s] = d.close, d.quote_volume
    zero += int((d.close <= 0).sum())
    r = np.log(d.close).diff()
    gap = d.index.to_series().diff().dt.days
    for t in r.index[(r.abs() > np.log(4))]:  # an open far from the last close with a calm day = a redenomination
        jumps.append((s, str(t.date()), int(gap[t]), round(float(np.exp(r[t])), 4), round(float(d.open[t] / d.close.shift()[t]), 4)))
    dup = d.index.duplicated().sum()
    assert not dup and d.index.is_monotonic_increasing, s
print("zero closes", zero, "big jumps (sym, day, gap, close ratio, open/prev close):")
print([j for j in jumps if j[0] in listed])
sd = pd.Series({s: c.pct_change().abs().median() for s, c in C.items() if s in listed}).sort_values()
print("quietest in list", {k: round(v * 100, 3) for k, v in sd.head(8).items()})
print("xB tokens in list", [s for s in listed if s.endswith("BUSDT") and C[s].index[0] >= pd.Timestamp("2026-01-01", tz="UTC")])
print("fx/peg/lev names", [s for s in listed if any(w in s[:-4] for w in ("USD", "EUR", "GBP", "AUD", "TRY", "PAX", "UST", "UP", "DOWN", "BULL", "BEAR", "DAI", "XAU"))])
# rebuild the list: 30 days of volume strictly before the 1st, and including the 1st
q = pd.DataFrame(Q)
q = q[[s for s in q if s in listed]]
res = []
for m, names in pit.items():
    t = pd.Timestamp(m + "-01", tz="UTC")
    if len(names) < 50:
        continue
    out = []
    for w in (q[(q.index >= t - pd.Timedelta(days=30)) & (q.index < t)], q[(q.index > t - pd.Timedelta(days=30)) & (q.index <= t)],
              q[(q.index >= t) & (q.index < t + pd.Timedelta(days=30))]):
        top = w.sum().sort_values(ascending=False)
        out.append(len(set(top[top > 0].index[:len(names)]) & set(names)) / len(names))
    res.append((m, *out))
r = pd.DataFrame(res, columns=["m", "before", "incl1st", "after"])
print(r[["before", "incl1st", "after"]].agg(["mean", "min"]).round(3).to_string())
nm = pd.Series({s: c.index[-1] for s, c in C.items() if s in listed})
print("dead", int((nm < pd.Timestamp("2026-11-24", tz="UTC")).sum()), "dead by year", nm[nm < "2026-11-24"].dt.year.value_counts().sort_index().to_dict())
known = "LEND ERD BCHABC USTC UST ANC MITH LUNA LUNC NANO XEM WAVES OMG BTT STORM HC MCO BTG FTT SRM TORN XMR EUR BUSD USDC TUSD PAXG BTCUP BTCDOWN".split()
print("known names in archive", [k for k in known if k + "USDT" in C], "missing", [k for k in known if k + "USDT" not in C])
