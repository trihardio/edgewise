"""One-minute gap map on the random sample: how often a minute closes past X, what is left at the next minute's open, and the pair's gain over 1..240 minutes."""
import numpy as np
import pandas as pd
from common import H

d = pd.concat([pd.read_parquet(p) for p in sorted((H / "cache").glob("m1s.part*"))])
L = pd.read_csv(H / "sample1m.csv").astype(str)
d["day"] = d.t.dt.strftime("%Y-%m-%d")
d = d.merge(L.drop_duplicates(["sym", "day"]), on=["sym", "day"])
d["g"], d["go"] = d.pc / d.sc - 1, d.po / d.so - 1
d["m"] = d.t.dt.hour * 60 + d.t.dt.minute
d = d.sort_values(["sym", "day", "m"], kind="stable").drop_duplicates(["sym", "day", "m"])
K = d[["sym", "day", "kind"]].iloc[::1440]
assert len(d) == 1440 * len(K)
M = {k: d[k].to_numpy().reshape(-1, 1440) for k in ("g", "go", "po", "so")}
kind, yr = K.kind.to_numpy(), K.day.str[:4].to_numpy()
rows = []
for sgn, kd in ((1, "hi"), (-1, "lo")):
    for x in (.005, .0075, .01, .015, .02, .03):
        ev = []
        G = sgn * M["g"]
        for i in np.flatnonzero(kind == kd):
            last = -999
            for t in np.flatnonzero(G[i] > x):
                if t - last >= 30 and t < 1440 - 245:
                    ev.append((i, t))
                last = t
        if len(ev) < 5:
            continue
        i, t = np.array(ev).T
        r = dict(side="above" if sgn > 0 else "below", x=x * 100, n=len(ev), days=len(set(i)), per_coin_day=len(ev) / (kind == kd).sum(), at_close=np.nanmean(G[i, t]) * 100, next_open=np.nanmean(sgn * M["go"][i, t + 1]) * 100, med_open=np.nanmedian(sgn * M["go"][i, t + 1]) * 100)
        for h in (1, 5, 15, 60, 240):
            pn = sgn * ((M["so"][i, t + 1 + h] - M["so"][i, t + 1]) - (M["po"][i, t + 1 + h] - M["po"][i, t + 1])) / M["so"][i, t + 1]
            r[f"gain{h}m"] = np.nanmean(pn) * 100
            if h == 60:
                r["win60"] = (pn[np.isfinite(pn)] > .007).mean() * 100
        r["years"] = " ".join(f"{y}:{(yr[i] == y).sum()}" for y in ("2020", "2021", "2022", "2023"))
        rows.append(r)
print(pd.DataFrame(rows).round(2).to_string(index=False))
