"""ES and NQ one-minute bars (2017-2026, already on disk) -> prices at fixed New York times and dollar volume of the last half hour."""
import pandas as pd, numpy as np, sys
from pathlib import Path
D = Path(__file__).parent / "data"; R = Path(__file__).resolve().parents[4] / "data/cache/lit_amd/raw"; T = ["09:30", "10:00", "12:00", "14:00", "14:30", "15:00", "15:30", "15:45", "15:50", "15:55", "16:00", "16:05", "16:15", "16:30", "18:05", "20:00", "03:00"]
for s, m in (("ES", 50), ("NQ", 20)):
    out = []
    for y in range(2017, 2027):
        d = pd.read_parquet(R / f"{s}_1m_{y}.parquet", columns=["time", "open", "close", "volume"]); t = pd.to_datetime(d["time"], utc=True).dt.tz_convert("America/New_York"); d["day"] = t.dt.tz_localize(None).dt.normalize(); d["m"] = t.dt.hour * 60 + t.dt.minute
        o = d.set_index(["day", "m"])["open"]; o = o[~o.index.duplicated()].unstack()
        px = {}
        for h in T:
            k = int(h[:2]) * 60 + int(h[3:]); px[h] = o[[c for c in range(k, k + 4) if c in o]].bfill(axis=1).iloc[:, 0]  # first open printed in the next 4 minutes
        x = pd.DataFrame(px); w = d[(d.m >= 930) & (d.m < 960)]; x["dv30"] = (w["close"] * w["volume"]).groupby(w.day).sum() * m; x["vol_all"] = d[(d.m >= 570) & (d.m < 960)].groupby("day").volume.sum(); out.append(x)
        if y in (2017, 2022): v = d.groupby(d.m // 60).volume.sum(); print(s, y, "busiest NY hours", v.nlargest(4).index.tolist())
    x = pd.concat(out); x = x[~x.index.duplicated()].sort_index(); x = x[x.index.day_of_week < 5]; x.to_parquet(D / f"{s}_marks.parquet")
    print(s, len(x), "missing at 16:00 by year", x["16:00"].isna().groupby(x.index.year).sum().to_dict()); g = np.log(x["18:05"] / x["16:00"]); print("biggest 16:00-18:05 jumps", g.abs().nlargest(6).round(3).rename(lambda i: str(i)[:10]).to_dict())
