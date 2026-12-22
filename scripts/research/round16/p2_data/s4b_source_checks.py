"""Faults in the project's existing caches (read only): duplicated timestamps, unsorted index, empty or NaN files, and
(bars with all-NaN prices). The panel dedupes (keeps the first bar) so these cannot reach it. Writes source_checks.csv.

  .venv/bin/python -I scripts/research/round16/p2_data/s4b_source_checks.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as c  # noqa: E402
from s1b_gaps import DISK  # noqa: E402

rows = []
for iv, dirs in DISK.items():
    for d in dirs:
        for f in sorted(d.glob("*.parquet")):
            df = pd.read_parquet(f)
            rows.append({"interval": iv, "dir": str(d.relative_to(c.ROOT)), "symbol": f.stem, "rows": len(df),
                         "dup_ts": int(df.index.duplicated().sum()), "sorted": bool(df.index.is_monotonic_increasing),
                         "nan_price_rows": int(df[["open", "high", "low", "close"]].isna().any(axis=1).sum())})
out = pd.DataFrame(rows)
out.to_csv(c.HERE / "source_checks.csv", index=False)
print(len(out), "source files;", int(out.dup_ts.sum()), "duplicated timestamps in", int((out.dup_ts > 0).sum()), "files;",
      int((~out["sorted"]).sum()), "unsorted;", int((out.rows == 0).sum()), "empty;", int(out.nan_price_rows.sum()), "NaN price rows")
