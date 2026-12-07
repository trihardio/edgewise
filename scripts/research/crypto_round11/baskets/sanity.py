"""Bar sanity on the full daily panel (2020-01..2026-10): flat days and zero opens by year, hours per day, and a
check of the spot first bars used for listing age. Writes sanity.json. No return is computed.

  .venv/bin/python -I scripts/research/crypto_round11/baskets/sanity.py
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

p = pd.read_parquet(lib.PANEL)
o, c, h, hr = p["open"], p["close"], p["high"], p["hours"]
live = o.notna()
yr = p.index.year
out = {"by_year": {}}
for y in sorted(set(yr)):
    m = yr == y
    L = live[m].to_numpy()
    flat = ((o[m] == c[m]) & (h[m] == o[m])).to_numpy() & L
    out["by_year"][int(y)] = {"coin_days": int(L.sum()), "flat_days": int(flat.sum()),
                              "flat_pct": round(float(flat.sum() / max(L.sum(), 1) * 100), 4),
                              "zero_or_negative_open": int(((o[m] <= 0).to_numpy() & L).sum()),
                              "days_under_24_hours_pct": round(float(((hr[m] < 24).to_numpy() & L).sum() / max(L.sum(), 1) * 100), 3)}
# spot first bars: a first bar with volume, and how far it is from the file's first row
gaps = []
for f in sorted(lib.SPOT.glob("*.parquet")):
    x = pd.read_parquet(f, columns=["open", "quote_volume"])
    v = x[x["quote_volume"] > 0]
    if len(v) and v.index[0] != x.index[0]:
        gaps.append([f.stem, str(x.index[0].date()), str(v.index[0].date())])
out["spot_files"] = len(list(lib.SPOT.glob("*.parquet")))
out["spot_first_row_without_volume"] = gaps[:20]
out["spot_first_row_without_volume_n"] = len(gaps)
lib.dump(out, "sanity.json")
print({y: (v["flat_pct"], v["zero_or_negative_open"]) for y, v in out["by_year"].items()}, len(gaps))
