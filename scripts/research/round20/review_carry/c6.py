import pandas as pd, numpy as np
D="scripts/research/round20/carry/data/"
IDX=pd.read_parquet(D+"p_bn_o.parquet").index
for v in ("bn","by","hl","spot","gs","bs"):
    o=pd.read_parquet(D+f"p_{v}_o.parquet"); a=o.loc["2026-11-30"].notna(); b=o.loc["2026-12-01"].notna(); c=o.loc["2026-12-15"].notna()
    q=pd.read_parquet(D+f"p_{v}_q.parquet").loc["2026-11-01":"2026-11-30"].median()
    print(v,"30 Nov",int(a.sum()),"1 Dec",int(b.sum()),"15 Dec",int(c.sum()),"| lost with volume over 5m/0.5m:",int((a&~b&(q>=(5e6 if v in("bn","by","hl") else 5e5))).sum()), sorted(o.columns[(a&~b&(q>=(5e6 if v in("bn","by","hl") else 5e5)))])[:40])
