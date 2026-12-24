import pandas as pd, numpy as np, pathlib
ME = pathlib.Path(__file__).resolve().parent
for n in ("mission", "has_E", "joiners", "dirsell"):
    q = pd.read_parquet(ME / f"data/kill_{n}.parquet"); q["g"] = q.oth - q.own - q.cost; u = q.groupby(["code", "k"]).agg(g=("g", "mean"), y=("d", lambda s: s.iloc[0].year)).reset_index(); c = u.groupby("code").g.sum().sort_values(ascending=False); cw = (q.w * q.g).groupby(q.code).sum().sort_values(ascending=False); r = u[~u.code.isin(c.index[:5])]; print(n, "kills", len(u), "stocks", len(c), "helped", round(float((u.g > 0).mean()), 2), "gain a kill %.1f, median %.1f, without best 5 stocks %.1f" % (100 * u.g.mean(), 100 * u.g.median(), 100 * r.g.mean()), "best by money", (100 * cw.head(5)).round(1).to_dict(), "total", round(100 * cw.sum(), 1))
