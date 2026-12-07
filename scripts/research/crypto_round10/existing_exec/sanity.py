"""Bar sanity on the design bars (perp 1h that traded + gap-fill days, cut at 2024-07-01): flat bars, zero or missing
prices, and halts by year, for 1h and the 1d bars built from them. Writes sanity.json."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib  # noqa: E402

rows = {}
for sym in lib.all_perps_before_cut():
    for tf in ("1h", "1d"):
        d = lib.bars(sym, tf)
        if d is None:
            continue
        y = d.index.year
        g = pd.DataFrame({"y": y, "n": 1, "flat": (d["high"] == d["low"]).astype(int),
                          "zero": ((d[["open", "high", "low", "close"]] <= 0).any(axis=1) | d.isna().any(axis=1)).astype(int)})
        gap = pd.Series(d.index).diff()
        g["gap_split"] = np.r_[0, (gap.iloc[1:] > lib.GAP[tf]).astype(int).to_numpy()]
        a = g.groupby("y")[["n", "flat", "zero", "gap_split"]].sum()
        for yr, r in a.iterrows():
            k = f"{tf}-{yr}"
            rows.setdefault(k, {"bars": 0, "flat": 0, "zero_or_nan": 0, "halt_splits": 0})
            rows[k]["bars"] += int(r["n"]); rows[k]["flat"] += int(r["flat"])
            rows[k]["zero_or_nan"] += int(r["zero"]); rows[k]["halt_splits"] += int(r["gap_split"])
(lib.OUT / "sanity.json").write_text(json.dumps(rows, indent=1))
for k in sorted(rows):
    r = rows[k]
    print(k, r["bars"], "flat %.4f%%" % (100 * r["flat"] / r["bars"]), "zero", r["zero_or_nan"], "splits", r["halt_splits"])
