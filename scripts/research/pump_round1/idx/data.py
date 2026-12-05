"""Pump round 1, IDX agent: the bar loader. Never lets a bar dated on/after 2024-01-01 become a DataFrame.

Reads the same on-disk cache the round 6 harness reads (data/cache/IDX-<SYM>_1d_<md5>.csv, window 2009-01-01..2026-11-28),
in chunks, cuts each chunk at CUT and stops reading at the first chunk that reaches CUT. Cleaning = market._clean and
market._drop_idx_filler (volume 0 and high == low rows dropped). The result is cached as a pickle of cut data only.
"""
from __future__ import annotations

import hashlib
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "src"))
from edgewise.backtest import batch  # noqa: E402

CUT = pd.Timestamp("2024-01-01", tz="UTC")  # HARD: no IDX bar on/after this date is ever loaded
OUT = ROOT / "data" / "results" / "research" / "pump_round1" / "idx"
PANEL = OUT / "panel.pkl"
COLS = ["open", "high", "low", "close", "volume"]


def load_stock(sym: str) -> pd.DataFrame | None:
    key = hashlib.md5(f"{sym}|1d|2009-01-01|2026-11-28".encode()).hexdigest()[:12]
    f = ROOT / "data" / "cache" / f"{sym.replace(':', '-')}_1d_{key}.csv"
    if not f.exists():
        return None
    parts = []
    for ch in pd.read_csv(f, chunksize=400):
        t = pd.to_datetime(ch["time"], utc=True)
        keep = (t < CUT).to_numpy()
        if keep.any():
            parts.append(ch[keep])
        if not keep.all():
            break
    if not parts:
        return None
    df = pd.concat(parts)
    df.index = pd.to_datetime(df.pop("time"), utc=True)
    df = df[COLS].astype(float)
    df = df[~df.index.duplicated()].sort_index().dropna(subset=["open", "high", "low", "close"])
    df = df[~((df["volume"] <= 0) & (df["high"] == df["low"]))]  # market._drop_idx_filler
    assert df.empty or df.index.max() < CUT, "bar on/after 2024-01-01 loaded"
    return df


def load_panel(refresh: bool = False) -> dict[str, pd.DataFrame]:
    if PANEL.exists() and not refresh:
        p = pickle.loads(PANEL.read_bytes())
    else:
        p = {}
        for s, _ in batch.universe_rows("idx_all"):
            df = load_stock(s)
            if df is not None and len(df) >= 200:
                p[s] = df
        OUT.mkdir(parents=True, exist_ok=True)
        PANEL.write_bytes(pickle.dumps(p))
    assert all(d.index.max() < CUT for d in p.values()), "bar on/after 2024-01-01 in panel"
    return p


if __name__ == "__main__":
    p = load_panel(refresh=True)
    last = max(d.index.max() for d in p.values())
    first = min(d.index.min() for d in p.values())
    print(f"{len(p)} stocks, {sum(map(len, p.values()))} bars, {first.date()}..{last.date()}")
