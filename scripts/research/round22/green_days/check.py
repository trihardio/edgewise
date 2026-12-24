"""Second way to the same figures: no lib, no drift, no renewal cost. Units of the day times the 2x-cost return of each book, summed. Also: money within its limits, no carry, no unit in a book before it is a year old."""
import json, pickle
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; R = pd.read_parquet(H / "data/R2.parquet").astype(float); fl = pd.read_parquet(H.parents[1] / "round21/review_portfolio/Rc.parquet", columns=["flowlist"]).flowlist
for nm, f, hows in (("greenest", "cr25_u10_nc", ("erc", "minvar")), ("balanced", "cr25_u15_nc", ("erc", "minvar", "half", "money")), ("richest", "rich_35_nc", ("half", "money"))):
    o = pickle.load(open(H / f"data/monthly_{f}.pkl", "rb")); M = {}
    for d, q in o.items():
        t = {}; k = [w for (p, n, h), w in q.items() if h in hows and w]
        for w in k:
            for b, v in w.items(): t[b] = t.get(b, 0) + v / len(k)
        M[d] = t
    W = pd.DataFrame(M).T.fillna(0); S = sum(W.shift(i) for i in range(12)) / 12; S = S["2022":"2026"]; D = S.reindex(pd.date_range("2022-01-01", "2026-11-30")).ffill(); r = (R.loc[D.index, D.columns].fillna(0) * D).sum(axis=1)
    x = pd.read_csv(H / f"data/returns_{nm}_2x.csv", index_col=0, parse_dates=True).ret; g = lambda z: [round(100 * ((1 + z).prod() ** (365 / len(z)) - 1), 1), round(z.mean() / z.std() * 365 ** .5, 2), round(100 * (z > 0).mean(), 1), round(100 * ((1 + z).resample("W").prod() > 1).mean(), 1), round(100 * ((1 + z).resample("ME").prod() > 1).mean(), 1)]
    print(nm, "file", g(x), "second way", g(r), "correlation", round(np.corrcoef(x, r)[0, 1], 4)); assert np.corrcoef(x, r)[0, 1] > .99 and not {"carry", "carry3"} & set(W)
    first = R.apply(lambda s: s.first_valid_index()); assert all(W.index[W[b] > 0][0] >= first[b] + pd.Timedelta(days=360) for b in W if (W[b] > 0).any())
