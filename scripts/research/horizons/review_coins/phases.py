"""Is the 1-day and 1-week held share stable over which fifth day is used? Every day scored, all five phases, own code again."""
import glob
import json
import os
import sys

import numpy as np
import pandas as pd

D = "data/cache/binance_vision/"
LV = np.array([.1, .25, .5, .75, .9])
pit = {m: set(v) for m, v in json.load(open(D + "pit_top250.json", encoding="utf-8")).items()}
end = pd.Timestamp("2026-11-27", tz="UTC")
MIX = {1: (.7, 0, "all"), 7: (.35, 0, "slow"), 30: (.1, .15, "all"), 91: (.2, 0, "all")}
out = {h: [] for h in MIX}
for s in sorted(set().union(*pit.values())):
    d = pd.read_parquet(D + f"spot_1d/{s}.parquet", columns=["close"]).close
    for _, e in d.groupby((d.index.to_series().diff().dt.days > 3).cumsum()):
        if len(e) < 121:
            continue
        x = np.log(e).asfreq("D").ffill()
        r2 = x.diff() ** 2
        p = {"fast": r2.ewm(alpha=.06, min_periods=20).mean(), "medium": r2.ewm(halflife=63, min_periods=60).mean(),
             "slow": r2.ewm(halflife=756, min_periods=120).mean(), "all": r2.rolling(1209, min_periods=120).mean()}
        full = x.reindex(pd.date_range(x.index[0], end)).ffill() if x.index[-1] < end else x
        keep = np.array([s in pit.get(t, ()) for t in x.index.strftime("%Y-%m")])
        for h, (a, b, c) in MIX.items():
            y = (full.shift(-h) - full).reindex(x.index)
            sg = np.sqrt(h * (a * p["fast"] + b * p["medium"] + (1 - a - b) * p[c]))
            own = x.diff(h)
            z1 = own / np.sqrt(h * p["fast"]).shift(h)
            f = pd.DataFrame({"y": y, "s": sg, "f": np.sqrt(h * p["fast"])}).astype("float32")
            f["ep"] = (x.index - pd.Timestamp("1970-01-01", tz="UTC")).days.astype("int32")
            for i in (0, 1, 2, 3, 4):  # B0 and B1 on the coin's own past only
                f[f"o{i}"] = own.rolling(1209 - h, min_periods=30).quantile(LV[i]).astype("float32")
                f[f"r{i}"] = z1.rolling(1209 - h, min_periods=30).quantile(LV[i]).astype("float32")
            out[h].append(f[keep & y.notna() & sg.notna()])
for h in MIX:
    d = pd.concat(out.pop(h))
    ep, y, s, f1 = d.ep.to_numpy(), d.y.to_numpy(float), d.s.to_numpy(float), d.f.clip(lower=1e-6).to_numpy(float)
    q, q1 = np.full((len(d), 5), np.nan), np.full((len(d), 5), np.nan)
    day = lambda t: (pd.Timestamp(t) - pd.Timestamp("1970-01-01")).days
    for yr in range(2022, 2027):
        now = (ep >= max(day(f"{yr}-01-01"), day("2022-07-01"))) & (ep < day(f"{yr + 1}-01-01"))
        past = ep + h < day(f"{yr}-01-01")
        z = np.quantile((y / s)[past], LV)
        q[now], q1[now] = (z - z[2]) * s[now, None], np.quantile((y / f1)[past], LV) * f1[now, None]
    qs = {"m": q, "B0own": d[[f"o{i}" for i in range(5)]].to_numpy(float), "B1own": d[[f"r{i}" for i in range(5)]].to_numpy(float) * f1[:, None], "B1pool": q1}
    L = {k: np.maximum(LV * (y[:, None] - v), (LV - 1) * (y[:, None] - v)).mean(1) for k, v in qs.items()}
    ok = np.isfinite(np.column_stack(list(L.values()))).all(1)
    hit = (y >= q[:, 0]) & (y <= q[:, 4])
    print(h, "all days", round(100 * hit[ok].mean(), 1), "phases", [round(100 * hit[ok & (ep % 5 == k)].mean(), 1) for k in range(5)],
          "| gain", {b: [round(100 * (1 - L["m"][w].mean() / L[b][w].mean()), 2) for w in [ok] + [ok & (ep % 5 == k) for k in range(5)]] for b in ("B0own", "B1own", "B1pool")})
    yr = pd.to_datetime(ep, unit="D").year
    print("   all days by year", {int(k): round(100 * hit[ok & (yr == k)].mean()) for k in range(2022, 2027)})
