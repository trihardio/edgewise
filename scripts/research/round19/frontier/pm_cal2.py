"""The clean version: on fixed calendar days look at every open market, with no use of its end date except as a filter known then. One row a market and date."""
import sys, json, numpy as np, pandas as pd
from pm_build import meta, D
SRC = sys.argv[1] if len(sys.argv) > 1 else "pm"
d = meta(SRC).set_index("id"); G = pd.date_range("2023-06-01", "2026-12-15", freq="7D", tz="UTC"); g = G.asi8 / (1e9 if G.unit == "ns" else 1e6 if G.unit == "us" else 1); rows = []
cols = {i: (e, c) for i, e, c in zip(d.index, d.end.astype("int64") / 10 ** {"ns": 9, "us": 6, "ms": 3, "s": 0}[d.end.dt.unit], d.closed.where(d.closed.notna(), d.end).astype("int64") / 10 ** {"ns": 9, "us": 6, "ms": 3, "s": 0}[d.closed.dt.unit])}
for l in open(D / f"{SRC}_px.jsonl"):
    try: x = json.loads(l)
    except ValueError: continue
    if x["id"] not in cols or len(x["h"]) < 3: continue
    t, p = np.array(x["h"]).T; e, c = cols[x["id"]]
    for a in range(*np.searchsorted(g, [t[0], t[-1]])):
        i = np.searchsorted(t, g[a], "right") - 1; j = i + 1
        if g[a] - t[i] > 86400 or j >= len(t) or t[j] - g[a] > 86400 or t[j] >= c or not .02 < p[i] < .98: continue
        k = np.searchsorted(t, g[a] - 7 * 86400, "right") - 1
        w = p[max(0, i - 56):i + 1]; mv = int((np.abs(np.diff(w)) > .0004).sum())      # how many price changes the last week showed: activity known then
        rows.append((x["id"], (e - g[a]) / 86400, g[a], p[i], p[j], t[j], p[k] if k >= 0 else np.nan, mv, i))
r = pd.DataFrame(rows, columns=["id", "H", "ts", "p0", "p1", "tfill", "p7", "moves", "seenpts"]).join(d, on="id"); r.to_parquet(D / f"{SRC}_weekly.parquet"); print(len(r), r.id.nunique(), r.ev.nunique())
