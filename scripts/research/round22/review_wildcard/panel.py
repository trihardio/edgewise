"""Hourly panel of Binance TRADIFI perps from the raw round 19 files (own loader, reviewer round 22)."""
import json
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "round19/frontier/data/tradfi"
OUT = Path(__file__).parent / "data"
def load():
    cols = {k: {} for k in ("o", "h", "l", "c", "qv", "fund", "n")}
    for f in sorted(SRC.glob("*.parquet")):
        d = pd.read_parquet(f)
        for k in cols: cols[k][f.stem] = d[k].astype("float64")
    P = {k: pd.DataFrame(v) for k, v in cols.items()}
    ix = pd.date_range(P["o"].index.min(), P["o"].index.max(), freq="h")
    return {k: v.reindex(ix) for k, v in P.items()}
def meta():
    return pd.DataFrame(json.load(open(SRC / "meta.json"))).set_index("symbol")
