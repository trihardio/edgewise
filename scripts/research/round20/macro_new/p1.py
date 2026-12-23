import pandas as pd, net
d = pd.read_parquet(net.D / "eia_NATGAS.parquet"); d["y"] = d.index.year; print(pd.crosstab(d.rel, d.y).to_string())
e = pd.read_parquet(net.D / "lse/calendar.parquet", columns=["event", "datetime", "date", "time", "region_code"]); x = e[e.event.str.contains("EIA Natural Gas St")]; print(x.iloc[[5, 30, 150, 151, 400]].to_string())
