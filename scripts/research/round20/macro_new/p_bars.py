import pandas as pd, numpy as np, net
for s in ("NATGAS", "CRUDEOIL"):
    fs = sorted((net.D / "lse").glob(f"{s}_*.parquet")); d = pd.concat([pd.read_parquet(f) for f in fs]); print(s, d.columns.tolist(), len(d), d.iloc[0].to_dict())
    tc = "time" if "time" in d else "timestamp"; t = pd.to_datetime(d[tc], utc=True).dt.tz_convert("America/New_York"); d.index = t; d = d.sort_index(); r = np.log(d.close).diff()
    wd = 3 if s == "NATGAS" else 2; q = d.index[(d.index.dayofweek == wd)]; g = r[q].abs().groupby([q.hour, q.minute]).mean().sort_values(ascending=False).head(5); print((g * 1e4).round(1).to_dict())
    y = d.index.year; print(pd.DataFrame(dict(n=d.close.groupby(y).size(), flat=(d.high == d.low).groupby(y).mean().round(3), zero=(d.open <= 0).groupby(y).sum(), maxj=r.abs().groupby(y).max().round(3), lo=d.close.groupby(y).min(), hi=d.close.groupby(y).max())).to_string())
