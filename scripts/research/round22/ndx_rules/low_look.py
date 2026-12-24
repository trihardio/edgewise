import pandas as pd
f = pd.read_parquet("data/low.parquet"); f = f[f.d >= "2015-01-01"]
print(" ".join(f"{d[2:7]}:" + ",".join(f"{r.t}{r.w1:.1f}/{r.w2:.1f}" for r in g.itertuples()) for d, g in f.groupby("d")))
