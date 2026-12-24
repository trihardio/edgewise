"""IDX hourly bars: 2020-23 from Kaggle, 2024-12 on from the app's own cache. One long parquet a period, WIB time, with checks by quarter."""
import glob, sys
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; C = H.parents[3] / "data/cache"
def show(d, n):
    d = d.sort_values(["sym", "time"]).reset_index(drop=True); q = d.time.dt.to_period("Q"); h = d.time.dt.hour
    g = d.groupby(q); print(n, len(d), d.sym.nunique(), d.time.min(), d.time.max())
    print(pd.DataFrame(dict(names=g.sym.nunique(), days=d.time.dt.normalize().groupby(q).nunique(), zero_vol=g.volume.apply(lambda v: (v == 0).mean()).round(2), bad=((d.high < d.low) | (d.close <= 0)).groupby(q).mean().round(4),
          v0_h9=((d.volume == 0) & (h == 9)).groupby(q).sum() / (h == 9).groupby(q).sum())).round(3).to_string())
    print("bars by hour", h.value_counts().sort_index().to_dict()); d.to_parquet(H / f"data/h_{n}.parquet")
a = []
for f in glob.glob(str(C / "kaggle_ihsg/hourly/*.csv")):
    d = pd.read_csv(f, parse_dates=["timestamp"]).rename(columns={"timestamp": "time"}); d["sym"] = Path(f).stem; a.append(d)
show(pd.concat(a).astype({k: "float32" for k in ("open", "high", "low", "close")}).drop_duplicates(["sym", "time"]), "old"); a = []
fs = pd.Series(glob.glob(str(C / "IDX-*_1h_*.csv"))); s = fs.str.extract(r"IDX-(.+?)_1h_")[0]
for c, g in fs.groupby(s):
    d = pd.concat([pd.read_csv(f) for f in sorted(g, key=lambda f: Path(f).stat().st_mtime)]); d["time"] = pd.to_datetime(d.time, utc=True).dt.tz_convert("Asia/Jakarta").dt.tz_localize(None)
    x = d.groupby("time").close.agg(["min", "max"]); dif = (x["max"] / x["min"] - 1 > .02).sum(); d = d.drop_duplicates("time", keep="last"); d["sym"] = c; a.append(d)
    if dif > 5: print("files disagree", c, int(dif))
show(pd.concat(a).astype({k: "float32" for k in ("open", "high", "low", "close")}), "new")
