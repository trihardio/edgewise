"""After the independent check: the 1-year range of a stock with the group's quantiles alone (k = 1e9) against k = 40, on the
rows the study scored (Yahoo history of listed stocks, forecasts from 2017)."""
import json

import common as c
import numpy as np
import pandas as pd
from common import hz

from lemma.research import stock_horizons as sh

d = pd.read_parquet(c.ROOT / "data/results/research/horizons/long_rows_1y.parquet")
d = sh.floored(d[d["y"].notna()].sort_values("date").reset_index(drop=True))
fit = hz.fitted("idx_stock")["families"]
fam = sh.family_of(d["v60"], d["raw"], np.sqrt(d["slow"]))
for f, b in fit.items():
    g = d[fam == f].reset_index(drop=True)
    g["s"] = hz.sigma(g, 252, tuple(b["spans"]["1y"]["mix"]))
    out = {}
    for k in (40, 1e9):
        q = c.walk(g, 252, 10, "s", k, range(2017, 2027))
        ok = np.isfinite(q[:, 0]) & (g["date"] >= "2017").to_numpy()
        y = g["y"].to_numpy()[ok]
        out[k] = (c.pinball(y, q[ok]), 100 * float(((y >= q[ok, 0]) & (y <= q[ok, 4])).mean()), g["date"][ok])
    a, z = out[40], out[1e9]
    lo, hi, n = c.boot(z[2], a[0] - z[0], 353)
    print(f, len(z[0]), f"held {a[1]:.1f} to {z[1]:.1f}, loss change {100 * (z[0].mean() / a[0].mean() - 1):+.2f}% (90%: {100 * -hi / a[0].mean():+.2f} to {100 * -lo / a[0].mean():+.2f}), {n} blocks")
    print(json.dumps({"held80": round(z[1], 1)}))
