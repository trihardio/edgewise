"""Does design data (outcomes finished by 2022-06-30) choose the same mixes and the zero middle?"""
import numpy as np
import pandas as pd

O = "scripts/research/horizons/review_coins/"
LV = np.array([.1, .25, .5, .75, .9])
USED = {"1d": (.7, 0, "all"), "1w": (.35, 0, "slow"), "1m": (.1, .15, "all"), "3m": (.2, 0, "all")}
p = pd.read_parquet(O + "panel.parquet", columns=["t", "n", "listed", "fast", "medium", "slow", "all"] + ["y" + s for s in USED])
p = p[p.listed & (p.n >= 120)].dropna(subset=["slow"])
G = [(a, b, r) for a in (0, .1, .2, .35, .5, .7, .9, 1) for b in (0, .15, .3, .5, .7, 1) for r in ("slow", "all") if a + b < 1 or (a + b == 1 and r == "slow")]
for s, h in {"1d": 1, "1w": 7, "1m": 30, "3m": 91}.items():
    e = p.t + pd.Timedelta(days=h)
    d = p[e <= pd.Timestamp("2022-06-30", tz="UTC")].dropna(subset=["y" + s])
    e, y, res = e[d.index] if d.index.is_unique else d.t + pd.Timedelta(days=h), d["y" + s].to_numpy(float), []
    for a, b, r in G:
        sg = np.sqrt(h * (a * d.fast + b * d.medium + (1 - a - b) * d[r])).to_numpy(float)
        L = {"raw": [], "zero": []}
        for yr in range(2018, 2023):
            past, now = (e < pd.Timestamp(f"{yr}-01-01", tz="UTC")).to_numpy(), (d.t.dt.year == yr).to_numpy()
            if past.sum() < 100:
                continue
            q = np.quantile(y[past] / sg[past], LV)
            for k, v in (("raw", q), ("zero", q - q[2])):
                u = y[now][:, None] - v * sg[now][:, None]
                L[k].append(np.maximum(LV * u, (LV - 1) * u).mean(1))
        res += [(np.concatenate(v).mean(), (a, b, r), k) for k, v in L.items()]
    res.sort(key=lambda v: v[0])
    raw = [v for v in res if v[2] == "raw"]
    me = next(v for v in res if v[1] == USED[s] and v[2] == "zero")
    print(s, "raw loss of the used mix % above best raw", round(100 * (next(v for v in raw if v[1] == USED[s])[0] / raw[0][0] - 1), 3), "best raw", raw[0][1], "best any", res[0][1:], "| used vs best any % worse", round(100 * (me[0] / res[0][0] - 1), 2), "zero vs raw on design %", round(100 * (1 - me[0] / next(v for v in raw if v[1] == USED[s])[0]), 2))
