"""Who are the daily short picks, and what happens to names LSE lacks."""
import numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parent / "data"
o = pd.read_parquet(D / "pred_open.parquet", filters=[("d", ">=", pd.Timestamp(2017, 1, 1))]); u = o[o.adv >= 1e8].copy(); u["rk"] = u.groupby("d").pr.rank(method="first"); s = u[u.rk <= 5]
lse = set(pd.read_parquet(D / "pairs.parquet", columns=["symbol"]).symbol); s = s.assign(miss=~s.sym.str.replace("-", ".", regex=False).isin(lse))
print("missing", s.groupby("miss").oc.agg(["mean", "size"]).round(4).to_string())
print("median price, adv m, atr, gap, ga, prv, pret, r5:", s[["raw", "adv", "atr", "xg", "ga", "prv", "pret", "r5"]].median().round(3).to_dict()); print("share raw<10", (s.raw < 10).mean().round(2), "unique", s.sym.nunique(), "er", s.er.mean().round(2), "k8", (s.k8 > 0).mean().round(2), "gap up", (s.xg > 0).mean().round(2))
print(s.groupby(pd.cut(s.xg, [-9, -.1, -.03, 0, .03, .1, 9])).oc.agg(["mean", "size"]).round(4).to_string())
print(s.sym.value_counts().head(25).to_dict())
for d in s.d.unique()[-4:]: print(str(d)[:10], [(a, round(b), round(c * 1e4)) for a, b, c in s[s.d == d][["sym", "pr", "oc"]].itertuples(index=False)])
g = s.groupby("d").oc.mean(); print("day std bps", round(g.std() * 1e4), "worst", (g.nlargest(5) * 1e4).round(0).to_dict()); w = -s.oc; print("hit", (w > 0).mean().round(3), "day hit", (g < 0).mean().round(3), "avg win", w[w > 0].mean().round(4), "avg loss", w[w < 0].mean().round(4), "trim 1%", w.clip(w.quantile(.01), w.quantile(.99)).mean().round(5), "median", w.median().round(5))
