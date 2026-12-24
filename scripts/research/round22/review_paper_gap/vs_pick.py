"""Average of all versions against the one picked each January by past Sharpe, at equal risk, from my own version tables."""
import numpy as np, pandas as pd
from vf_build import D
def stat(x): q = (1 + x).cumprod(); return "%.1f%% %.2f dd %.1f" % (100 * (q.iloc[-1] ** (365.25 / len(x)) - 1), x.mean() / x.std() * 365.25 ** .5, 100 * (1 - q / q.cummax().clip(lower=1)).max())
rng = np.random.default_rng(1)
for f, y0, start in (("vf_versions_0001", 2022, "2021-06-01"), ("cn_versions", 2021, "2020-02-01")):
    M = pd.read_parquet(D / f"{f}.parquet")[start:"2026-11-30"]; one = []
    for y in range(y0, 2027): p = M[:str(y - 1)]; g = (p.mean() / p.std()).fillna(-9).idxmax(); one.append(M.loc[str(y), g]); print("  ", y, g)
    one = pd.concat(one); a = M.mean(axis=1)[str(y0):]; d = a - one * a.std() / one.std(); blind = [np.concatenate([M.loc[str(y)].to_numpy()[:, rng.integers(M.shape[1])] for y in range(y0, 2027)]) for _ in range(1000)]; s = np.array([b.mean() / b.std() * 365.25 ** .5 for b in blind])
    print(f, "| January pick", stat(one), "| average", stat(a), "| difference at equal risk, points a year", {int(y): round(100 * float(v), 1) for y, v in d.groupby(d.index.year).sum().items()}, "t %.1f" % (d.mean() / d.std() * len(d) ** .5), "| one version drawn blind each year: median Sharpe %.2f, average beats %.0f%%" % (np.median(s), 100 * (s < a.mean() / a.std() * 365.25 ** .5).mean()))
