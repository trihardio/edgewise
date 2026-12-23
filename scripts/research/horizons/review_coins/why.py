"""Why my chance ranks coins differently from theirs: split each into its base share and its fitted part."""
import numpy as np
import pandas as pd

O = "scripts/research/horizons/review_coins/"
th = pd.read_parquet("data/results/research/horizons/coins_test_beat_1m.parquet")
th["t"] = th.date.dt.tz_localize("UTC")
th["sym"] = [k + "~0" if "#" not in k else k.split("#")[0] + "~" + str(int(k.split("#")[1]) - 1) for k in th.key]
p = pd.read_parquet(O + "panel.parquet", columns=["t", "sym", "n", "slow", "y1m", "b1m", "b3m", "b12m", "dv", "age", "vb", "bt1m", "cnt1m"])
a = pd.read_parquet("data/results/research/horizons/coins_panel.parquet", columns=["key", "date", "rel1m", "rel3m", "rel12m", "dayvol", "age", "size"])
d = th.merge(a, on=["key", "date"], suffixes=("", "_a")).merge(p, on=["t", "sym"], suffixes=("_th", "")).merge(pd.read_parquet(O + "beat_1m.parquet"), on=["t", "sym"])
print(len(d), "corr of signals", {x: round(d[x].corr(d[y]), 4) for x, y in (("rel1m", "b1m"), ("rel3m", "b3m"), ("rel12m", "b12m"), ("dayvol", "dv"), ("age_th", "age"), ("size", "vb"))})
d["model"] = 2 * d["mod"] - d["base"]
d["mybase"] = d.bt1m / d.cnt1m
d["ret"] = np.expm1(d.y1m.astype(float))
d["calm"] = -d.slow
print("corr within date, their mod vs mine", round(d.groupby("t")[["mod", "pr"]].corr().iloc[::2, 1].mean(), 2))
for by in ("mod", "base", "model", "pr", "mybase", "calm", "rel1m", "rel3m", "rel12m", "age", "size"):
    e = d.dropna(subset=[by])
    r = e.groupby("t")[by].rank(pct=True, method="first")
    s = 100 * (e.ret[r > .8].groupby(e.t).mean() - e.ret[r <= .2].groupby(e.t).mean())
    m = s.groupby(s.index.strftime("%Y-%m")).mean()
    print(f"{by:7s} {s.mean():+.1f} by year {m.groupby(m.index.str[:4]).mean().round(1).to_dict()} rank corr with calm {e.groupby('t')[[by, 'calm']].corr('spearman').iloc[::2, 1].mean():+.2f}")
