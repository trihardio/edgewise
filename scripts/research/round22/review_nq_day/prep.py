"""Reviewer's own loader: 1-minute LSE files -> New York session grids. No lab code used."""
import numpy as np, pandas as pd, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]
RAW = ROOT / "data/cache/lit_amd/raw"
HERE = Path(__file__).resolve().parent

def load(m, fresh=True):
    fs = [RAW / f"{m}_1m_{y}.parquet" for y in range(2017, 2027)]
    if fresh:
        fs.append(ROOT / f"scripts/research/round22/nq_day/data/sealed/{m}_1m_fresh.parquet")
    d = pd.concat([pd.read_parquet(f, columns=["time", "open", "high", "low", "close", "volume"]) for f in fs], ignore_index=True)
    d = d.drop_duplicates("time", keep="first").sort_values("time")
    d["ny"] = d.time.dt.tz_convert("America/New_York")
    return d.reset_index(drop=True)
