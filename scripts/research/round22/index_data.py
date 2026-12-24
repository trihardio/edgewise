"""Writes DATA.md: every data table on disk with rows, columns and dates, so that no lab searches or downloads twice.

Reads parquet footers only (no table is loaded). Files that differ only in a coin, stock, date or number are shown as one line.
"""
from __future__ import annotations

import collections
import re
from pathlib import Path

import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[3]
PLACES = [ROOT / "data" / "cache", *(ROOT / "scripts" / "research" / f"round{n}" for n in range(16, 22))]
KINDS = {".parquet", ".npy", ".npz", ".csv", ".gz", ".zip", ".db", ".sqlite", ".jsonl", ".feather"}


def dates(f: pq.ParquetFile) -> str:
    for i, name in enumerate(f.schema_arrow.names):
        if re.search(r"date|time|ts$|index|day|open_time", name, re.I):
            lo = hi = None
            for g in range(f.metadata.num_row_groups):
                s = f.metadata.row_group(g).column(i).statistics if i < f.metadata.num_columns else None
                if s and s.has_min_max:
                    lo, hi = s.min if lo is None else min(lo, s.min), s.max if hi is None else max(hi, s.max)
            if lo is not None:
                return f"{name} {str(lo)[:10]} to {str(hi)[:10]}"
    return ""


def main() -> None:
    out = ["# Data on disk (written by index_data.py; look here before any download)", "",
           "One line a folder and file type. `n` = files, then size, an example file, its rows and columns, its dates. A date range is the example's, not the group's.", ""]
    for place in PLACES:
        groups: dict[tuple[str, str], list[Path]] = collections.defaultdict(list)
        for p in place.rglob("*"):
            if p.suffix in KINDS and p.is_file() and "__pycache__" not in p.parts and "heavy" not in p.parts:
                groups[(str(p.parent.relative_to(ROOT)), p.suffix)].append(p)
        out += [f"## {place.relative_to(ROOT)}", ""]
        for (folder, kind), files in sorted(groups.items()):
            mb = sum(p.stat().st_size for p in files) / 1e6
            if mb < 0.3:
                continue
            # few files: each is its own table; many: one example stands for all
            for p in (sorted(files) if len(files) <= 12 else [max(files, key=lambda p: p.stat().st_size)]):
                size = p.stat().st_size / 1e6 if len(files) <= 12 else mb
                if size < 0.3:
                    continue
                info = ""
                if kind == ".parquet":
                    try:
                        f = pq.ParquetFile(p)
                        cols = f.schema_arrow.names
                        info = f"{f.metadata.num_rows:,} x {len(cols)} [{', '.join(map(str, cols[:9]))}{' ...' if len(cols) > 9 else ''}] {dates(f)}"
                    except Exception as e:
                        info = f"unreadable: {type(e).__name__}"
                many = f"n={len(files)} " if len(files) > 12 else ""
                out.append(f"- `{folder}/{p.name}` {many}{size:,.0f} MB {info}".rstrip())
        out.append("")
    (Path(__file__).parent / "DATA.md").write_text("\n".join(out), encoding="utf-8")
    print(len(out), "lines")


if __name__ == "__main__":
    main()
