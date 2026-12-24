"""One trials.csv from every search of this lab."""
import re

import pandas as pd
from eng import ME

rows = []
for f in ("trials_usd", "trials_usd2_btc0.0", "trials_usd2_btc0.05", "trials_idr_btc0.0", "trials_idr_btc0.05"):
    t = pd.read_csv(ME / f"{f}.csv")
    k = [c for c in t if c not in ("cagr", "vol", "sharpe", "dd", "turn")]
    rows.append(pd.DataFrame({"search": f, "version": t[k].astype(str).agg(" ".join, axis=1), "cagr": t.cagr, "sharpe": t.sharpe, "fall": t.dd}))
for f, search in (("run4", "committee"), ("run5", "checks"), ("run6", "final"), ("run7", "last checks"), ("run8", "slices"), ("ind", "industries")):
    for l in (ME / f"data/{f}.txt").read_text().splitlines():
        m = re.search(r"(-?[\d.]+) vol +[\d.]+ sh +(-?[\d.]+) fall +([\d.]+)", l)
        if m:
            rows.append(pd.DataFrame({"search": [search], "version": [l.split("|")[0][:40].strip()], "cagr": [float(m[1])], "sharpe": [float(m[2])], "fall": [float(m[3])]}))
for l in (ME / "data/idx1.txt").read_text().splitlines():
    p = l.split()
    if len(p) == 12 and p[1].isdigit():
        rows.append(pd.DataFrame({"search": ["idx baskets"], "version": [" ".join(p[:4])], "cagr": [float(p[4])], "sharpe": [None], "fall": [float(p[5])]}))
t = pd.concat(rows, ignore_index=True)
t.to_csv(ME / "trials.csv", index=False)
print(len(t), t.groupby("search").size().to_dict())
