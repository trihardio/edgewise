import pandas as pd, numpy as np, net
e = pd.read_parquet(net.D / "events.parquet"); x = e[e.name == "EIA Natural Gas Stocks Change"].drop_duplicates("date").set_index("date"); d = pd.read_parquet(net.D / "eia_NATGAS.parquet"); d.index = d.index.date.astype(str)
x.index = x.index.astype(str); d["A"] = x.actual; d["C"] = x.consensus; d["F"] = x.forecast; d["rx"] = (np.log(d["10:35"] / d["10:30"]) * 1e4).round(); d["rx2"] = (np.log(d["10:40"] / d["10:25"]) * 1e4).round()
print(d[["A", "C", "F", "a", "c", "rx", "rx2"]].iloc[[3, 4, 5, 60, 61, 62, 63, 64, 65, 300, 301, 302, 303, 304, 480, 481, 482, 483, 484, 485, 486]].to_string()); d["su"] = -(d.a - d.c) / 1e9
print(d.groupby(d.index.str[:4]).apply(lambda g: pd.Series(dict(c5=g.su.corr(g.rx, method="spearman"), c10=g.su.corr(g.rx2, method="spearman"), n=len(g), sd=g.su.std(), miss=g.c.isna().mean()))).round(2).to_string())
