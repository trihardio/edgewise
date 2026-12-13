"""Print compact tables from out/ (bounded output). Usage: show.py versions design|all [cols...]"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parent / "out"
pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 40)

if __name__ == "__main__":
    what, tag = sys.argv[1], sys.argv[2]
    cols = sys.argv[3:] or None
    df = pd.read_csv(OUT / f"{what}_{tag}.csv")
    if len(sys.argv) > 3 and sys.argv[3].startswith("period="):
        df = df[df.period == sys.argv[3].split("=")[1]]
        cols = sys.argv[4:] or None
    print((df[cols] if cols else df).to_string(index=False)[:3900])
