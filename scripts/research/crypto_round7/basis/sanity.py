"""Premium-index bar sanity by year (cut at 2024-07-01): bars, missing hours inside a perp's span, flat bars
(high = low), zero-sample bars, |close| > 5% and the median |close|. Prints one table.

  .venv/bin/python -I scripts/research/crypto_round7/basis/sanity.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

rows = []
for f in sorted(lib.PREM.glob("*.parquet")):
    d = lib.premium(f.stem)
    if d is None or d.empty:
        continue
    span = pd.date_range(d.index[0], d.index[-1], freq="1h")
    miss = pd.Series(1, index=span.difference(d.index))
    y = d.index.year
    g = pd.DataFrame({"bars": 1, "flat": (d["p_high"] == d["p_low"]).astype(int), "zero_n": (d["samples"] == 0).astype(int),
                      "big": (d["p_close"].abs() > 0.05).astype(int), "absc": d["p_close"].abs()}, index=d.index)
    t = g.groupby(y).agg(bars=("bars", "sum"), flat=("flat", "sum"), zero_n=("zero_n", "sum"), big=("big", "sum"))
    t["missing"] = miss.groupby(miss.index.year).sum().reindex(t.index).fillna(0)
    t["perps"] = 1
    rows.append(t)
    rows[-1]["med_abs_pct"] = g.groupby(y)["absc"].median() * 100
tab = pd.concat(rows).groupby(level=0).agg(perps=("perps", "sum"), bars=("bars", "sum"), missing=("missing", "sum"),
                                          flat=("flat", "sum"), zero_n=("zero_n", "sum"), big=("big", "sum"),
                                          med_abs_pct=("med_abs_pct", "median"))
print(tab.round(4).to_string())
