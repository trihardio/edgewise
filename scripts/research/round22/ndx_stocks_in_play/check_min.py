"""Minutes (LSE) against daily bars (Yahoo) by year: open, high, low, close, volume, holes."""
import numpy as np, pandas as pd, glob
from pathlib import Path
D = Path(__file__).resolve().parent / "data"
m = pd.concat([pd.read_parquet(f) for f in glob.glob(str(D / "min/part_*.parquet"))])
et = m.time.dt.tz_localize("UTC").dt.tz_convert("America/New_York"); m["mi"] = et.dt.hour * 60 + et.dt.minute - 570; r = m[(m.mi >= 0) & (m.mi < 390)].sort_values(["ls", "d", "mi"])
g = r.groupby(["ls", "d"]).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), v=("volume", "sum"), nb=("mi", "size"), m0=("mi", "min"), m1=("mi", "max")).reset_index()
x = pd.read_parquet(D / "panel.parquet", columns=["sym", "d", "o", "h", "l", "c", "v", "pc", "atr", "gap"], filters=[("d", ">=", pd.Timestamp(2017, 1, 1))]); x["ls"] = x.sym.str.replace("-", ".", regex=False)
g = g.merge(x, on=["ls", "d"], suffixes=("", "y"))
for a in "ohlc": g["e" + a] = (g[a] / g[a + "y"] - 1) * 1e4
y = g.d.dt.year; T = pd.DataFrame({"n": g.groupby(y).size(), **{f"{a}_med|abs|": g.groupby(y)["e" + a].apply(lambda s: s.abs().median()) for a in "ohlc"}, **{f"{a}_>50bp": g.groupby(y)["e" + a].apply(lambda s: (s.abs() > 50).mean() * 100) for a in "ohlc"},
  "o_mean": g.groupby(y).eo.apply(lambda s: s.clip(-500, 500).mean()), "vol": (g.v / g.vy).groupby(y).median(), "bars": g.groupby(y).nb.median(), "bars<300": g.groupby(y).nb.apply(lambda s: (s < 300).mean() * 100), "first>1": g.groupby(y).m0.apply(lambda s: (s > 1).mean() * 100)})
print(T.round(1).to_string()); print("wrong scale", ((g.c / g.cy - 1).abs() > .1).sum(), g[(g.c / g.cy - 1).abs() > .1][["ls", "d", "c", "cy"]].head(5).to_string(header=False)); g.to_parquet(D / "chk.parquet")
